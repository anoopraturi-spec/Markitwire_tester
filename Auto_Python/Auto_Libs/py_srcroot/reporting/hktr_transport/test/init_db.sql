CREATE OR REPLACE package hkmadeliverytest IS
    procedure dequeue_hktr_direct_msg(wait_time_in in number, payload_out out clob, no_messages_out out varchar2);
    procedure set_hktr_direct_sent(report_msg_id_in in raw, msg_payload_in in clob default null);
    procedure set_hktr_direct_error(report_msg_id_in in raw, error_msg_in in clob);
    TYPE reportspec IS record (
        id_num number,
        payload clob
    );
END hkmadeliverytest;
/
SHOW ERRORS;
DROP type reportspec;
/
DROP TABLE hkmadeliverytest_state;
/
CREATE TABLE hkmadeliverytest_state (
  file_id NUMBER,
  report_msg_id raw(16),
  payload clob,
  status varchar(256),
  error varchar(256) default null
);
CREATE OR REPLACE PACKAGE BODY hkmadeliverytest IS

    procedure dequeue_hktr_direct_msg(wait_time_in in number, payload_out out clob, no_messages_out out varchar2)
        is
            cursor my_cursor is
                SELECT
                    file_id, payload FROM hkmadeliverytest_state
                    WHERE status = 'Ready';
            report reportspec;
            v_count number;
        begin
            no_messages_out := 'F';
            OPEN my_cursor;
            FETCH my_cursor INTO report;

            IF my_cursor%NOTFOUND
            THEN
               no_messages_out := 'T';
            ELSE
                UPDATE hkmadeliverytest_state SET status = 'Dequeued' WHERE file_id = report.id_num;
                payload_out := report.payload;
            END IF;
            CLOSE my_cursor;
        end;

    procedure set_hktr_direct_sent(report_msg_id_in in raw, msg_payload_in in clob)
        is
        begin
            UPDATE hkmadeliverytest_state SET status='Sent', error='' WHERE report_msg_id = report_msg_id_in;
        end;

    procedure set_hktr_direct_error(report_msg_id_in in raw, error_msg_in in clob)
        is
        begin
            UPDATE hkmadeliverytest_state SET status='Error', error=error_msg_in WHERE report_msg_id = report_msg_id_in;
        end;

END hkmadeliverytest;
/
SHOW ERRORS;
