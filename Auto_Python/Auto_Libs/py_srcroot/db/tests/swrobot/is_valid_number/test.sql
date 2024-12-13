DECLARE
    
BEGIN

    IF swshared_owner.swnumeric.is_valid_number
        (   '1234',
            '9999'
        )
    THEN
    
        NULL;
    
    ELSE
    
        RAISE_APPLICATION_ERROR
        (   -20001,
            'Invalid number'
        );
    
    END IF;
    
END;
