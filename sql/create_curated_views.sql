CREATE OR REPLACE VIEW v_kpi AS
SELECT gender, age, admission_type_id, discharge_disposition_id,
       readmit_30d, num_lab_procedures, num_medications,
       number_inpatient, number_emergency, number_outpatient,
       time_in_hospital, a1c_high, los_bucket
FROM v_clean;
