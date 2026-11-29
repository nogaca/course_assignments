from io import BytesIO
import json

import pytest
from openpyxl import load_workbook

from app import analyze_fasta, app, calculate_molecular_weight, parse_fasta


def test_single_protein_length():
    # One protein with six amino acids should have length 6.
    result = parse_fasta(">protein_one\nACDEFG")

    assert result == [{"name": "protein_one", "length": 6}]


def test_multiple_protein_lengths():
    # Each FASTA record should be returned with its own name and length.
    result = parse_fasta(">first\nACD\n>second\nWYKL")

    assert result == [
        {"name": "first", "length": 3},
        {"name": "second", "length": 4},
    ]


def test_sequence_split_across_lines():
    # Sequence lines in one FASTA record should be joined before counting.
    result = parse_fasta(">protein_one\nACD\nEFG")

    assert result == [{"name": "protein_one", "length": 6}]


@pytest.mark.parametrize("fasta_text", ["", "ACDEFG"])
def test_empty_or_invalid_fasta(fasta_text):
    # Empty input and sequence text without a FASTA header should be rejected.
    with pytest.raises(ValueError):
        parse_fasta(fasta_text)


def test_molecular_weight_in_kda():
    # Biopython calculates ACD as 307.3235 Da, or 0.31 kDa when rounded.
    assert calculate_molecular_weight("ACD") == 0.31


def test_unsupported_amino_acid_has_clear_error():
    # Unsupported amino acid letters should identify the protein and explain the issue.
    with pytest.raises(ValueError, match="Protein 'protein_one'.*unsupported amino acid"):
        analyze_fasta(">protein_one\nACZ")


def test_excel_export_contains_analysis_results():
    # The download endpoint should return a workbook with names, lengths, and kDa.
    results = [
        {"name": "protein_one", "length": 3, "molecular_weight_kda": 0.31}
    ]
    response = app.test_client().post(
        "/download", data={"results_json": json.dumps(results)}
    )

    assert response.status_code == 200
    assert "protein_sequence_analysis.xlsx" in response.headers["Content-Disposition"]

    workbook = load_workbook(BytesIO(response.data))
    sheet = workbook.active
    assert [cell.value for cell in sheet[1]] == [
        "Protein name",
        "Length (amino acids)",
        "Molecular weight (kDa)",
    ]
    assert [cell.value for cell in sheet[2]] == ["protein_one", 3, 0.31]