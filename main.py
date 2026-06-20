from src import generate_mock_documents, ocr_engine, ingestion_engine


def main():
    print("===================================================================")
    print(" SEMI-AUTOMATED ARCHIVAL INGESTION PIPELINE")
    print("===================================================================\n")

    # Setup data environment securely
    generate_mock_documents.setup_directories()
    generate_mock_documents.generate_mock_image()
    generate_mock_documents.generate_mock_proofread_file()

    # Phase 1: Machine Digitization
    ocr_engine.run_ocr_pipeline()

    # Phase 2 is manual human-in-the-loop validation (Simulated above)
    print("\n[PHASE 2] Human-in-the-Loop Validation (Manual Step Acknowledged)\n")

    # Phase 3: Machine Ingestion
    ingestion_engine.compile_structured_database()

    print("\n===================================================================")
    print(" PIPELINE COMPLETE: Check results/structured_database.xlsx")
    print("===================================================================")


if __name__ == "__main__":
    main()
