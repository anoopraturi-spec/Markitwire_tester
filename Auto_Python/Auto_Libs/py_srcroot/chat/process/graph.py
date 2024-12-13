import networkx as nx

def filter(G, initial, filter = lambda s, t, key, d: True):

    H = nx.MultiDiGraph(name = G.name, **G.graph)
    boundary = set([initial])
    states = set()

    while boundary:
        for source in boundary:
            properties = G.node[source]
            H.add_node(source, **properties)

        next_gen = set()
        for source in boundary:
            for s, t, tran, d in G.edges_iter(source, keys=True, data=True):
                if filter(s,t,tran,d):
                    next_gen.add(t)
                    H.add_edge(
                        s,
                        t,
                        key = tran,
                        **d)

        states.update(boundary)
        boundary = next_gen.difference(states)

    return H

def create_partition(values, equiv):

    partition = []

    while values:
        match = values[0]
        matches = [match]
        mismatches = []
        for n in values[1:]:
            if equiv(match, n):
                matches.append(n)
            else:
                mismatches.append(n)
        values = mismatches
        partition.append(matches)

    return partition

def create_partition_map(partition):

    n = 0
    partition_map = {}
    for block in partition:
        for element in block:
            partition_map[element] = n
        n += 1
    return partition_map

def quotient_graph(G, initial, partition):

    T = nx.MultiDiGraph(name = G.name)
    node_map = create_partition_map(partition)

    T.add_node(node_map[initial])

    for u,v, k in G.edges_iter(keys = True):
        T.add_edge(node_map[u], node_map[v], k)

    for node, d in G.nodes_iter(data=True):
        td = T.node[node_map[node]]
        if d and not td:
            T.node[node_map[node]] = dict(d)

    for s,t,k,d in G.edges_iter(keys=True, data=True):
        s,t = node_map[s], node_map[t]
        if not T[s][t][k]:
            T[s][t][k] = dict(d)
    return T, node_map

def transform(G, node_fun = None, key_fun = None, data_fun = None):

    H = nx.MultiDiGraph(name = G.name)
    mapping = {}
    for node in G:
        if node_fun:
            u = node_fun(node)
        else:
            u = node
        H.add_node(u, **G.node[node])
        mapping[node] = u

    for u,v,key,d in G.edges_iter(keys=True, data=True):
        u = mapping[u]
        v = mapping[v]
        if key_fun:
            key = key_fun(key)

        if data_fun:
            d = data_fun(d)

        H.add_edge(u,v,key = key,**d)

    return H, mapping

def convert_nodes_to_numbers(G, minimum = 0):
    """Given G return H whose nodes are numbers.

    We need this because the nx.convert_node_labels_to_integers also
    renames the keys (and we use transitions as keys)."""

    i = minimum
    map = {}
    for node in G:
        map[node] = i
        i += 1

    def node_fun(u):
        return map[u]

    return transform(G, node_fun)

def minimum_equiv_quotient_for_graph(G):
    """Work out the partition required to construct minimum equivalent graph.

    The algorithm works as follows. Any node u can be viewed as the root of a possibly infinite tree.
    The tree is formed by unfolding the sub-graph reachable from u. So we aim to equate all nodes u,v which
    unfold into the same tree.

    First, we cut down on work by finding a reasonable initial partition of equivalence candidates
    by partitioning nodes by their out-labels. We call two nodes locally equivalent if they have the same out-labels.

    Next we have to refine this partition. We compare all pairs u,v (u!=v) of locally equivalent nodes.
    Now, the trick here is to observe that if they aren't all equivalent then there must be at least one pair
    whose immediate ancestors are not locally equivalent. Otherwise transitivity would mean that they were all
    equivalent to arbitrary depth.

    We could apply this principal iteratively to refine the partition until it refines no further,
    but a book-keeping optimisation (inspired by Hopcroft-Ullman) means we can do this in one go.
    """

    def compare(u,v):

        if G.node[u] != G.node[v]:
            return False

        ukd = {}
        vkd = {}
        for source, target, key, data in G.edges_iter(u, keys=True, data=True):
            ukd[key] = data
        for source, target, key, data in G.edges_iter(v, keys=True, data=True):
            vkd[key] = data

        if sorted(ukd.keys()) != sorted(vkd.keys()):
            return False
        return all(ukd[k] == vkd[k] for k in ukd)

    local_equiv_candidates = create_partition(G.nodes(), compare)
    equiv_map = create_partition_map(local_equiv_candidates)

    def locally_different(u,v):
        return equiv_map[u] != equiv_map[v]

    local_equiv_pairs = []
    for block in local_equiv_candidates:
        l = len(block)
        for i in xrange(l):
            for j in xrange(i+1, l):
                local_equiv_pairs.append((block[i], block[j]))

    def matches(u,v):
        matches = []
        for u1,d in G[u].iteritems():
            for v1, d1 in G[v].iteritems():
                if d == d1:
                    matches.append((u1,v1))
        return matches

    # book keeping of proofs of inequivalence
    D = nx.DiGraph()
    diffs = set()

    def def_diff(u,v):
        deps = []
        for u1,v1 in matches(u,v):
            if locally_different(u1, v1):
                D.add_node((u,v))
                diffs.add((u,v))
                return True
            else:
                deps.append((u1,v1))
            D.add_edge((u1,v1), (u,v))

    for u,v in local_equiv_pairs:
        def_diff(u,v)

    boundary = diffs

    while boundary:
        boundary = set(nx.node_boundary(D, boundary))
        diffs.update(boundary)
        boundary.difference_update(diffs)

    finally_equiv_pairs = set()
    for pair in local_equiv_pairs:
        if not pair in diffs:
            finally_equiv_pairs.add(pair)
    partition = create_partition(G.nodes(), lambda u,v: (u,v) in finally_equiv_pairs or (v,u) in finally_equiv_pairs)
    return partition

def is_deterministic(G):

    for n in G.nodes_iter():

        keys = set()
        trans = []

        for u,v,tran in G.edges_iter(n, keys=True):
            keys.add(tran)
            trans.append(tran)

        if len(keys) != len(trans):
            for k in keys:
                trans.remove(k)
            print 'NON-DET(%s): %s' % (G.name, trans)
            return False

    return True

def minimise(G, initial):

    G, mapping = convert_nodes_to_numbers(G)
    initial_as_num = mapping[initial]

    G, mapping = quotient_graph(
            G,
            initial_as_num,
            minimum_equiv_quotient_for_graph(G))

    return G, mapping[initial_as_num]

def join(G, Ginitial, H, Hinitial, equiv):
    """Find restricted product of two graphs where edges in the product are shared by both sides.

    The product is an intersection as well - a path is in intersection(G, H) iff it is in both G and H.
    However, the product structure of the graph is important as it lets you spot the trace of G in H and H in G."""

    P = nx.MultiDiGraph()
    initial = (Ginitial, Hinitial)
    P.add_node(initial)

    def get_matched_edges(node):

        matches = []
        gn, hn = node
        for sg,tg,trang,datag in G.edges(gn, keys=True, data=True):
            for sh,th,tranh,datah in H.edges(hn, keys=True, data=True):
                if equiv(trang, tranh,datag, datah):
                    matches.append((tg,th,trang, tranh))
                    break
        return matches

    boundary = set([initial])
    visited = set()

    while boundary:
        new_boundary = set()
        for node in boundary:
            matches = get_matched_edges(node)
            for g, h, trang, tranh in matches:
                new_node = (g,h)
                P.add_edge(node, new_node, key = (trang, tranh))
                new_boundary.add(new_node)
        visited.update(boundary)
        boundary = new_boundary.difference(visited)

    return P, initial

def trace(G, Ginitial, H, Hinitial, equiv = lambda trang, tranh, datag, datah: trang == tranh):
    """Return a record of where the graph of G reaches inside H."""

    P, initial = join(G, Ginitial, H, Hinitial, equiv)
    trace = set()
    for (_,hs), (_,ht), (_,tranh) in P.edges_iter(keys=True):
        trace.add((hs, ht, tranh))

    return trace

def project(G, Ginitial, H, Hinitial, equiv):

    # shared behaviour
    P, initial = join(G, Ginitial, H, Hinitial, equiv)

    Q = nx.MultiDiGraph(name = H.name)

    for s,t,(gk,hk) in P.edges_iter(keys=True):
        _, hs = s
        _, ht = t
        data = H[hs][ht][hk]
        Q.add_edge(s,t,hk, **data)

    assert P.number_of_edges() == Q.number_of_edges()

    for node in Q.nodes_iter():
        gs,hs = node
        Q.node[node] = H.node[hs]

    return Q, initial
