#include <Python.h>
#include <sys/mman.h>
#include <cstdio>
#include <algorithm>
#include <ext/hash_map>

using namespace std;
using namespace __gnu_cxx;

// precomputed hashtable lengths
static const unsigned long PRIMES[] =
{
    53ul, 97ul, 193ul, 389ul, 769ul,
    1543ul, 3079ul, 6151ul, 12289ul, 24593ul,
    49157ul, 98317ul, 196613ul, 393241ul, 786433ul,
    1572869ul, 3145739ul, 6291469ul, 12582917ul, 25165843ul,
    50331653ul, 100663319ul, 201326611ul, 402653189ul, 805306457ul,
    1610612741ul, 3221225473ul, 4294967291ul
};

struct msg_t
{
    int name;
    int sid;
    char* guid;
    int time;
    int sub_time;
    int sprocs_start;
    int sprocs_end;
};

struct msglist_t
{
    msg_t msg;
    msglist_t* next;
};

size_t map_sz;

msglist_t* MAP;

typedef struct   // shared pointers (are incremented when adding msgs)
{
    msglist_t* LISTS;
    char* GUIDS;
} pointers_t;

pointers_t* pointers;

extern "C" {
    // Python API:
    static PyObject* pyapistats_parse_time_stamp(PyObject* self,
                                                 PyObject* args)
    {
        const char* timestamp;

        if (!PyArg_ParseTuple(args, "s", &timestamp))
            return NULL;

        const int S = 10000, M = 60 * S, H = 60 * M;

        // HH:MM:SS.mmmmmm
        return Py_BuildValue("i",
                             H * (10 * (timestamp[0] - '0') + (timestamp[1] - '0')) +
                             M * (10 * (timestamp[3] - '0') + (timestamp[4] - '0')) +
                             S * (10 * (timestamp[6] - '0') + (timestamp[7] - '0')) +
                             (1000 * (timestamp[9] - '0') +
                              100 * (timestamp[10] - '0') +
                              10 * (timestamp[11] - '0') +
                              (timestamp[12] - '0')));
    }

    static PyMethodDef PyApiStatsMethods[] = {
        { "parseTimeStamp", pyapistats_parse_time_stamp, METH_VARARGS,
          "parse PERFSTATS logs timestamp." },

        { "parseTimeStamp", pyapistats_parse_time_stamp, METH_VARARGS,
          "parse PERFSTATS logs timestamp." },

        { "parseTimeStamp", pyapistats_parse_time_stamp, METH_VARARGS,
          "parse PERFSTATS logs timestamp." },

        { NULL, NULL, 0, NULL }  /* Sentinel */
    };

    PyMODINIT_FUNC init_pyapi_stats(void)
    {
        (void)Py_InitModule("_pyapi_stats", PyApiStatsMethods);
    }

    // Ctypes API - shared memory hashtable implementation:
    void pyapistats_hashmap_init(size_t sz)
    {
        // store hashtable length for modulo calculation
        const size_t num_primes = sizeof(PRIMES) / sizeof(*PRIMES);
        map_sz = *min(
            lower_bound(PRIMES, PRIMES + num_primes, sz),
            PRIMES + num_primes - 1);

        pointers = (pointers_t*)mmap(
            0, sizeof(pointers), PROT_READ | PROT_WRITE,
            MAP_SHARED | MAP_ANONYMOUS, 0, 0);

        // next_prime for hash table:
        MAP = (msglist_t*)mmap(
            0, sizeof(msglist_t) * map_sz, PROT_READ | PROT_WRITE,
            MAP_SHARED | MAP_ANONYMOUS, 0, 0);

        // allocate another msglist_t[] for hash collisions:
        pointers->LISTS = (msglist_t*)mmap(
            0, sizeof(msglist_t) * sz, PROT_READ | PROT_WRITE,
            MAP_SHARED | MAP_ANONYMOUS, 0, 0);

        // preallocate large space for guids:
        // (each needs to be shorter than 50 chars)
        pointers->GUIDS = (char*)mmap(
            0, sz * 50, PROT_READ | PROT_WRITE,
            MAP_SHARED | MAP_ANONYMOUS, 0, 0);

        // empty hash table:
        memset(MAP, 0, sizeof(msglist_t) * map_sz);
        memset(pointers->LISTS, 0, sizeof(msglist_t) * sz);
    }

    void pyapistats_add_msg(int   name,
                            int   sid,
                            char* guid,
                            int   time,
                            int   sub_time,
                            int   sprocs_start,
                            int   sprocs_end)
    {
        // locking is implemented in Python
        msg_t* msg;

        msglist_t* head = &(MAP[hash < const char* > ()(guid) % map_sz]);
        if (head->msg.guid)
        {
            // hash already contains some message - append new one to the end
            while (head->next)
                head = head->next;
            head->next = (pointers->LISTS++);
            msg = &(head->next->msg);
        }
        else
        {
            // new GUID
            msg = &(head->msg);
        }

        // "allocate" part of GUID space for this guid
        msg->guid = strcpy(pointers->GUIDS, guid);
        pointers->GUIDS += strlen(guid) + 1;

        // put remaining data into hashtable:
        msg->name = name;
        msg->sid = sid;
        msg->time = time;
        msg->sub_time = sub_time;
        msg->sprocs_start = sprocs_start;
        msg->sprocs_end = sprocs_end;
    }

    const msg_t* pyapistats_get_msg(const char* guid)
    {
        msglist_t* head = &(MAP[hash < const char* > ()(guid) % map_sz]);
        while (strcmp(head->msg.guid, guid) != 0)
        {
            head = head->next;
            if (!head)
            {
                // missing GUID - return null pointer
                return 0;
            }
        }
        return &(head->msg);
    }
}
