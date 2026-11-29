import json
from io import BytesIO

from Bio.SeqUtils import molecular_weight
from flask import Flask, render_template, request, send_file
from openpyxl import Workbook

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


def parse_fasta_records(fasta_text):
    """Return protein names and sequences from FASTA-formatted text."""
    records = []
    protein_name = None
    sequence_parts = []

    for line in fasta_text.splitlines():
        line = line.strip()
        if not line:
            continue

        if line.startswith(">"):
            if protein_name is not None:
                sequence = "".join(sequence_parts)
                if not sequence:
                    raise ValueError(f"The sequence for '{protein_name}' is empty.")
                records.append({"name": protein_name, "sequence": sequence})

            protein_name = line[1:].strip()
            if not protein_name:
                raise ValueError("Every FASTA header needs a protein name after '>'.")
            sequence_parts = []
        else:
            if protein_name is None:
                raise ValueError("Sequence text must start with a FASTA header beginning with '>'.")
            sequence_parts.append(line)

    if protein_name is None:
        raise ValueError("Enter or upload at least one FASTA sequence.")

    sequence = "".join(sequence_parts)
    if not sequence:
        raise ValueError(f"The sequence for '{protein_name}' is empty.")
    records.append({"name": protein_name, "sequence": sequence})

    return records


def parse_fasta(fasta_text):
    """Return protein names and lengths, preserving the original parser API."""
    return [
        {"name": record["name"], "length": len(record["sequence"])}
        for record in parse_fasta_records(fasta_text)
    ]


def calculate_molecular_weight(sequence):
    """Return a protein's theoretical molecular weight in kDa."""
    try:
        weight_in_da = molecular_weight(sequence, seq_type="protein")
    except ValueError as exc:
        raise ValueError(
            "Invalid or unsupported amino acid character. Use standard one-letter amino acid symbols."
        ) from exc

    return round(weight_in_da / 1000, 2)


def analyze_fasta(fasta_text):
    """Return each protein's name, length, and molecular weight in kDa."""
    results = []
    for record in parse_fasta_records(fasta_text):
        try:
            weight_in_kda = calculate_molecular_weight(record["sequence"])
        except ValueError as exc:
            raise ValueError(f"Protein '{record['name']}': {exc}") from exc

        results.append(
            {
                "name": record["name"],
                "length": len(record["sequence"]),
                "molecular_weight_kda": weight_in_kda,
            }
        )

    return results


def create_excel_file(results):
    """Create an in-memory Excel workbook from protein analysis results."""
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Protein analysis"
    sheet.append(["Protein name", "Length (amino acids)", "Molecular weight (kDa)"])

    for protein in results:
        sheet.append(
            [protein["name"], protein["length"], protein["molecular_weight_kda"]]
        )
        sheet.cell(row=sheet.max_row, column=3).number_format = "0.00"

    output = BytesIO()
    workbook.save(output)
    output.seek(0)
    return output


@app.route("/", methods=["GET", "POST"])
def index():
    """Show the input form and analyze pasted or uploaded FASTA text."""
    results = None
    error = None

    if request.method == "POST":
        input_mode = request.form.get("input_mode", "paste")

        try:
            if input_mode == "upload":
                fasta_file = request.files.get("fasta_file")
                if fasta_file is None or not fasta_file.filename:
                    raise ValueError("Choose a FASTA file to analyze.")
                try:
                    fasta_text = fasta_file.read().decode("utf-8")
                except UnicodeDecodeError as exc:
                    raise ValueError("The uploaded file must be a UTF-8 text file.") from exc
            else:
                fasta_text = request.form.get("fasta_text", "")

            results = analyze_fasta(fasta_text)
        except ValueError as exc:
            error = str(exc)

    return render_template("index.html", results=results, error=error)


@app.route("/download", methods=["POST"])
def download_excel():
    """Return the displayed analysis results as an Excel workbook."""
    try:
        results = json.loads(request.form["results_json"])
        if not isinstance(results, list) or not all(
            isinstance(protein, dict)
            and {"name", "length", "molecular_weight_kda"}.issubset(protein)
            for protein in results
        ):
            raise ValueError("Invalid results")
    except (KeyError, json.JSONDecodeError, TypeError, ValueError):
        return "Unable to create the Excel file from these results.", 400

    return send_file(
        create_excel_file(results),
        as_attachment=True,
        download_name="protein_sequence_analysis.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


if __name__ == "__main__":
    app.run(debug=True)