# Day 06 – Extended Protein Sequence Analyzer

## About the Project

For this assignment, I extended my protein sequence analyzer from Day 04 and Day 05 by adding new features that make the application more useful for biological research.

## New Features

- **Molecular weight calculation:** Calculates the theoretical molecular weight of each protein based on its amino acid sequence using Biopython. The results are displayed in kDa, rounded to two decimal places.
- **Excel export:** Allows users to download the results table as an Excel file containing protein names, sequence lengths, and molecular weights.
- **Information button:** Opens a pop-up explaining what the application does, the accepted FASTA format, and how the values are calculated. This feature was suggested by another student during the peer review assignment.
- **Input validation:** Displays an error message when unsupported amino acid characters are detected.

The molecular weight calculation does not account for post-translational modifications or bound ligands.

## Using AI

I used GitHub Copilot in Agent mode within VS Code.

I copied my previous application and automated tests into the day06 folder and asked Copilot to:

- Add molecular weight calculations using Biopython.
- Add Excel export using openpyxl.
- Add an information button with a short explanation.
- Preserve the existing design and functionality.
- Update requirements.txt.
- Add automated tests for the new features.
- Modify only the files inside the day06 folder.

## Testing

I manually tested the application using three protein sequences and verified that the results displayed on the website matched the exported Excel file.

I also checked that the information button worked correctly.

All eight automated tests passed successfully.

## How to Run the Application

From the day06 folder, install the required Python packages:

```bash
python3 -m pip install -r requirements.txt
```

Run the application:

```bash
python3 -m flask --app app.py run --port 5001
```

Open your browser and go to:

http://127.0.0.1:5001

To stop the application, press Ctrl+C in the terminal.

**Note for Windows users:** If the `python3` command does not work, use `python` instead.

## How to Use the Application

1. Upload a FASTA file or paste protein sequences directly into the text box.
2. Click "Analyze sequences".
3. View the protein lengths and molecular weights in the results table.
4. Click "Download Excel" to save the results.

## How to Run the Tests

From the day06 folder, run:

```bash
python3 -m pytest test_protein_lengths.py -q
```

Expected result: 8 passed.