import os
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import fitz  # PyMuPDF for handling PDFs
import traceback

def select_tsv_file():
    """Prompt user to select a .tsv file and return its path."""
    return filedialog.askopenfilename(
        title="Select .tsv file",
        filetypes=[("TSV files", "*.tsv"), ("All files", "*.*")]
    )

def select_pdfs():
    """Prompt user to select multiple fillable PDF files and return their paths."""
    return filedialog.askopenfilenames(
        title="Select fillable PDFs",
        filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
    )

def select_output_directory():
    """Prompt user to select an output directory and return its path."""
    return filedialog.askdirectory(title="Select Output Directory")

def fill_pdf_form(pdf_template, data_row, output_path):
    """Fill a PDF form with data from a single row using PyMuPDF and save it."""
    try:
        # Open the PDF form template
        pdf_document = fitz.open(pdf_template)
        
        for page_num in range(pdf_document.page_count):
            page = pdf_document.load_page(page_num)
            form_fields = page.widgets()

            for field in form_fields:
                field_name = field.field_name

                if field_name in data_row:
                    # Update the field value
                    field.field_value = str(data_row[field_name])

                    # Force update the appearance
                    field.update()

        # Save the filled PDF
        pdf_document.save(output_path)
        pdf_document.close()

    except Exception as e:
        error_msg = f"Error filling PDF form: {pdf_template}\nError: {str(e)}"
        messagebox.showerror("Error", error_msg)
        print(traceback.format_exc())

def main():
    root = tk.Tk()
    root.withdraw()  # Hide the root window

    try:
        # Step 1: Select the .tsv file
        tsv_file = select_tsv_file()
        if not tsv_file:
            messagebox.showerror("Error", "No .tsv file selected. Exiting program.")
            return

        # Step 2: Select multiple fillable PDFs
        pdf_files = select_pdfs()
        if not pdf_files:
            messagebox.showerror("Error", "No PDF files selected. Exiting program.")
            return

        # Step 3: Read the .tsv file into a DataFrame
        try:
            data = pd.read_csv(tsv_file, delimiter='\t')
            if data.empty:
                raise ValueError("The .tsv file is empty or could not be read.")
        except Exception as e:
            messagebox.showerror("Error", f"Error reading .tsv file: {str(e)}")
            print(traceback.format_exc())
            return

        # Step 4: Select the output directory for filled PDFs
        output_directory = select_output_directory()
        if not output_directory:
            messagebox.showerror("Error", "No output directory selected. Exiting program.")
            return

        # Step 5: Fill each PDF file with data from the .tsv file
        for index, data_row in data.iterrows():
            for pdf_file in pdf_files:
                output_pdf_path = os.path.join(output_directory, f"{os.path.basename(pdf_file).replace('.pdf', '')}_filled_{index + 1}.pdf")
                fill_pdf_form(pdf_file, data_row, output_pdf_path)

        # Step 6: Ask the user if they want to print the filled PDFs
        print_prompt = messagebox.askyesno("Print PDFs", "Do you want to print the newly created PDFs?")
        if print_prompt:
            for index, data_row in data.iterrows():
                for pdf_file in pdf_files:
                    output_pdf_path = os.path.join(output_directory, f"{os.path.basename(pdf_file).replace('.pdf', '')}_filled_{index + 1}.pdf")
                    os.startfile(output_pdf_path, "print")

        messagebox.showinfo("Process Completed", "PDF generation and printing process completed.")

    except Exception as e:
        error_msg = f"An unexpected error occurred: {str(e)}"
        messagebox.showerror("Error", error_msg)
        print(traceback.format_exc())

if __name__ == "__main__":
    main()
