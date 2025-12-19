# Hierarchical Federated Learning Systematic Review - Data Synthesis

This repository contains computational scripts and data synthesis pipeline for a systematic literature review examining quality-aware aggregation mechanisms in hierarchical federated learning under Non-IID conditions.

## 📊 Study Overview

- **Period:** January 2017 - October 2025
- **Papers Analyzed:** 62 studies (from 391 initial records)
- **Databases:** Scopus, IEEE Xplore, ACM Digital Library, ScienceDirect
- **Data Points:** 2,480 (62 papers × 40 extraction fields)

## Repository Structure

```
├── Scripts/              # Data synthesis pipeline
│   ├── phase7_full_synthesis_pipeline.py    # Master orchestrator
│   ├── validate_abstract_data.py            # Data validation
│   ├── generate_figures_final.py            # Figure generation
│   └── ...
├── Tables/              # Extraction data and results
│   └── S5_Master_Extraction_Cleaned.csv     # Master extraction matrix
├── Logs/                # Validation reports
└── README.md
```

## Requirements

```bash
pip install pandas numpy matplotlib seaborn scipy
```

## Running the Synthesis Pipeline

```bash
# Full pipeline execution
python Scripts/phase7_full_synthesis_pipeline.py

# Individual validation
python Scripts/validate_abstract_data.py
python Scripts/audit_abstract_data.py

# Generate figures
python Scripts/generate_figures_final.py
```

## Key Files

- **S5_Master_Extraction_Cleaned.csv**: 62 papers × 40 fields (2,480 data points)
- **phase7_full_synthesis_pipeline.py**: 5-stage synthesis (validation → cleaning → analysis → visualization → verification)
- **Abstract_Data_Validation_Log.txt**: Quality control log documenting 144 missing values and 12 inconsistencies

## Citation

If you use this data or scripts, please cite:

```bibtex
@article{YourName2025,
  title={The Structural-Algorithmic Mismatch In Hierarchical Federated Learning: A Systematic Review Of Quality-Aware Aggregation Under Non-IID Data},
  author={[Your Name]},
  journal={[Target Journal]},
  year={2025}
}
```

## License

[MIT]
