
BEGIN;

-- ==========================================
-- 005: SCHEME APPLICATION CHECKLISTS SEED
-- ==========================================

-- 1. PM-KISAN CHECKLIST

WITH inserted_checklist AS (
    INSERT INTO public.scheme_application_checklists
        (scheme_id, checklist_title, checklist_description)
    SELECT
        s.scheme_id,
        'PM-KISAN Application Checklist',
        'Initial document and application preparation checklist.'
    FROM public.schemes s
    WHERE s.scheme_code = 'IN-PM-KISAN'
      AND NOT EXISTS (
          SELECT 1
          FROM public.scheme_application_checklists c
          WHERE c.scheme_id = s.scheme_id
            AND c.checklist_title = 'PM-KISAN Application Checklist'
      )
    RETURNING checklist_id
)
INSERT INTO public.scheme_application_checklist_items
    (checklist_id, item_title, item_description, item_type,
     is_mandatory, display_order)
SELECT checklist_id, item_title, item_description, item_type,
       true, display_order
FROM inserted_checklist
CROSS JOIN (VALUES
    ('Identity Information', 'Keep required identity information ready.', 'other', 1),
    ('Bank Account Details', 'Keep bank account details ready for verification.', 'other', 2),
    ('Land Records', 'Keep applicable land ownership records ready.', 'other', 3),
    ('Application Review', 'Review the application details before submission.', 'other', 4)
) AS items(item_title, item_description, item_type, display_order);


-- 2. LADKI BAHIN YOJANA CHECKLIST

WITH inserted_checklist AS (
    INSERT INTO public.scheme_application_checklists
        (scheme_id, checklist_title, checklist_description)
    SELECT
        s.scheme_id,
        'Ladki Bahin Application Checklist',
        'Initial document and application preparation checklist.'
    FROM public.schemes s
    WHERE s.scheme_code = 'MH-LADKI-BAHIN'
      AND NOT EXISTS (
          SELECT 1
          FROM public.scheme_application_checklists c
          WHERE c.scheme_id = s.scheme_id
            AND c.checklist_title = 'Ladki Bahin Application Checklist'
      )
    RETURNING checklist_id
)
INSERT INTO public.scheme_application_checklist_items
    (checklist_id, item_title, item_description, item_type,
     is_mandatory, display_order)
SELECT checklist_id, item_title, item_description, item_type,
       true, display_order
FROM inserted_checklist
CROSS JOIN (VALUES
    ('Identity Information', 'Keep required identity information ready.', 'other', 1),
    ('Residence Information', 'Keep Maharashtra residence proof ready, if required.', 'other', 2),
    ('Bank Account Details', 'Keep bank account details ready.', 'other', 3),
    ('Application Review', 'Review the application details before submission.', 'other', 4)
) AS items(item_title, item_description, item_type, display_order);


-- 3. LEK LADKI YOJANA CHECKLIST

WITH inserted_checklist AS (
    INSERT INTO public.scheme_application_checklists
        (scheme_id, checklist_title, checklist_description)
    SELECT
        s.scheme_id,
        'Lek Ladki Application Checklist',
        'Initial document and application preparation checklist.'
    FROM public.schemes s
    WHERE s.scheme_code = 'MH-LEK-LADKI'
      AND NOT EXISTS (
          SELECT 1
          FROM public.scheme_application_checklists c
          WHERE c.scheme_id = s.scheme_id
            AND c.checklist_title = 'Lek Ladki Application Checklist'
      )
    RETURNING checklist_id
)
INSERT INTO public.scheme_application_checklist_items
    (checklist_id, item_title, item_description, item_type,
     is_mandatory, display_order)
SELECT checklist_id, item_title, item_description, item_type,
       true, display_order
FROM inserted_checklist
CROSS JOIN (VALUES
    ('Girl Child Information', 'Keep beneficiary information ready.', 'other', 1),
    ('Family Information', 'Keep family details ready for verification.', 'other', 2),
    ('Birth Record', 'Keep the applicable birth record ready.', 'other', 3),
    ('Bank Account Details', 'Keep applicable bank account details ready.', 'other', 4),
    ('Application Review', 'Review the application details before submission.', 'other', 5)
) AS items(item_title, item_description, item_type, display_order);

COMMIT;
