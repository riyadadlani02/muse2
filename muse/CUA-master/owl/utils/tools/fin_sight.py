import json
import base64
from typing import List, Dict, Any
import sys # For command line arguments

# Assume google.generativeai is installed
import google.genai as genai
import google.genai.types as genai_types
from dotenv import load_dotenv

load_dotenv()

# Attempt to import requests, suggest installation if missing
try:
    import requests
except ImportError:
    print("Warning: 'requests' library not found. URL fetching will not work.")
    print("Please install it: pip install requests")
    requests = None

from camel.toolkits import FunctionTool

# --- Gemini Configuration Assumption ---
# Assume GOOGLE_API_KEY environment variable is set and valid.
# genai.configure() will be called inside __init__.
# -------------------------------------

class FinSightTool:
    """
    Simplified AI finance agent using Gemini for document processing and analysis.
    Assumes environment (API key, libraries) is correctly configured.
    """

    def __init__(self, model_name="gemini-2.0-flash"):
        """Initialize the FinSightTool and the Gemini client."""
        self.model_name = model_name
        # Initialize the Gemini Client
        # Assumes GOOGLE_API_KEY is set in the environment or configured elsewhere
        self.client = genai.Client()
        # Removed global configure and model initialization

    def _call_gemini(self, prompt_parts: list) -> str:
        """Simplified helper function to call the Gemini API using the client."""
        # Assume self.client is initialized and prompt_parts are valid
        try:
            # Use client.models.generate_content, passing the model name
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt_parts
            )
            return response.text
        except Exception as e:
            # Simplified error logging
            print(f"Error calling Gemini API: {e}")
            # Return an error message instead of raising complex exceptions
            # Or return None/empty string depending on desired behavior
            return json.dumps({"error": f"Gemini API call failed: {str(e)}"}) # Return error as JSON string

    def process_document_ocr(self, document_base64: str, mime_type: str) -> Dict[str, Any]:
        """
        Parses a financial document (base64) using Gemini.
        Extracts structured data: vendor, date, total, items.
        Simplified error handling.
        """
        try:
            # Decode base64 directly
            doc_bytes = base64.b64decode(document_base64)

            # Prepare the document part
            doc_part = genai_types.Part.from_bytes(
                data=doc_bytes,
                mime_type=mime_type
            )

            # Prepare prompt
            prompt = [
                 "Analyze this financial document (e.g., receipt, invoice, PDF page). ",
                 "Extract the following information in JSON format: ",
                 "vendor (string), date (string, YYYY-MM-DD format if possible), ",
                 "total_amount (float), currency (string, e.g., USD), ",
                 "line_items (list of objects, each with 'description' (string) and 'amount' (float)). ",
                 "If information is not found, use null for the value. Respond ONLY with the JSON object.",
                 doc_part,
            ]

            response_text = self._call_gemini(prompt)

            # Basic JSON parsing attempt
            try:
                # print(f"Response text: {response_text}")
                response_text = response_text.replace("```json", "").replace("```", "")
                structured_data = json.loads(response_text)
                # Check if the response itself was an error from _call_gemini
                if isinstance(structured_data, dict) and "error" in structured_data:
                    return structured_data # Forward the error
                return {"structured_data": structured_data, "status": "success"}
            except json.JSONDecodeError:
                # Handle cases where response isn't valid JSON or was an error string
                print(f"Could not parse Gemini response as JSON: {response_text[:100]}...")
                return {"error": "Failed to parse structured data from OCR response.", "raw_text": response_text, "status": "error"}

        except Exception as e:
            print(f"Error during OCR processing: {e}")
            return {"error": f"An unexpected error occurred during OCR: {str(e)}", "status": "error"}


    def categorize_expense(self, structured_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Classifies the expense based on structured data using Gemini.
        Simplified error handling.
        """
        try:
            expense_summary = f"Vendor: {structured_data.get('vendor', 'N/A')}, Items: {json.dumps(structured_data.get('line_items', []))}, Total: {structured_data.get('total_amount', 'N/A')}"
            prompt = [
                f"Analyze the following expense data: {expense_summary}\n\n",
                "Assign a relevant business expense category (e.g., Software/SaaS, Travel, Marketing, Office Supplies, Meals & Entertainment, Professional Services, Utilities, Other). ",
                "Provide only the category name as a single string.",
            ]
            category = self._call_gemini(prompt).strip()

            # Check if the response was an error JSON from _call_gemini
            try:
                error_check = json.loads(category)
                if isinstance(error_check, dict) and "error" in error_check:
                    return error_check
            except json.JSONDecodeError:
                pass # It's likely the actual category string, continue

            categorized_info = structured_data.copy()
            categorized_info["category"] = category
            return {"categorized_expense": categorized_info, "status": "success"}

        except Exception as e:
            print(f"Error during expense categorization: {e}")
            return {"error": f"An error occurred during categorization: {str(e)}", "status": "error"}

    def forecast_burn(self, historical_data: List[Dict[str, Any]], current_cash: float = 0.0) -> Dict[str, Any]:
        """
        Analyzes historical expenses using Gemini for burn rate/runway.
        Simplified error handling.
        """
        if not historical_data:
            return {"error": "No historical data provided for forecasting.", "status": "error"}

        try:
            history_summary = json.dumps(historical_data[-20:], indent=2) # Limit history size
            prompt = [
                f"Analyze the following historical expense data:\n{history_summary}\n\n",
                "Based on this data, estimate the average monthly burn rate. ",
                "Provide a brief analysis of spending trends if any are apparent. ",
            ]
            if current_cash > 0:
                prompt.append(f"Given a current cash balance of {current_cash}, estimate the remaining financial runway in months. ")
            prompt.append(
                 "\nReturn the result as a JSON object with keys: 'analysis' (string), 'estimated_monthly_burn' (float), and 'runway_months' (integer, or null if current_cash not provided/applicable). Respond ONLY with the JSON object."
            )

            response_text = self._call_gemini(prompt)

            # Basic JSON parsing attempt
            try:
                response_text = response_text.replace("```json", "").replace("```", "")
                forecast_result = json.loads(response_text)
                # Check if the response itself was an error from _call_gemini
                if isinstance(forecast_result, dict) and "error" in forecast_result:
                     return forecast_result # Forward the error
                forecast_result["status"] = "success"
                return forecast_result
            except json.JSONDecodeError:
                print(f"Could not parse Gemini forecast response as JSON: {response_text[:100]}...")
                return {"error": "Failed to parse structured data from forecast response.", "raw_analysis": response_text, "status": "error"}

        except Exception as e:
            print(f"Error during burn forecasting: {e}")
            return {"error": f"An error occurred during forecasting: {str(e)}", "status": "error"}

    def detect_anomalies(self, expenses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Uses Gemini to identify potential anomalies in expenses.
        Simplified error handling.
        """
        if not expenses:
            return {"anomalies": [], "status": "success"}

        try:
            expense_summary = json.dumps(expenses, indent=2)
            prompt = [
                f"Analyze the following list of expenses for potential anomalies:\n{expense_summary}\n\n",
                "Identify any unusual patterns, potential duplicate charges (based on similar vendor, date, amount), ",
                "or expenses that are significantly higher than others in the list or typical for their category. ",
                "Return the findings as a JSON list of objects. Each object should have 'type' (string, e.g., 'Duplicate', 'High Spend', 'Unusual Category/Vendor'), ",
                "'details' (string, explaining the anomaly), and 'relevant_expense_data' (object or list of objects, containing the anomalous expense(s)). ",
                "If no anomalies are found, return an empty list. Respond ONLY with the JSON list.",
            ]

            response_text = self._call_gemini(prompt)

            # Basic JSON parsing attempt
            try:
                response_text = response_text.replace("```json", "").replace("```", "")
                anomalies = json.loads(response_text)
                # Check if the response itself was an error from _call_gemini
                if isinstance(anomalies, dict) and "error" in anomalies:
                    return anomalies # Forward the error
                # Basic check if it's a list
                if not isinstance(anomalies, list):
                     raise ValueError("Response was not a list as expected.")
                return {"anomalies": anomalies, "status": "success"}
            except (json.JSONDecodeError, ValueError) as e:
                print(f"Could not parse Gemini anomaly response as JSON list: {e} - Response: {response_text[:100]}...")
                return {"error": "Failed to parse structured data from anomaly detection response.", "raw_findings": response_text, "status": "error"}

        except Exception as e:
            print(f"Error during anomaly detection: {e}")
            return {"error": f"An error occurred during anomaly detection: {str(e)}", "status": "error"}

    def generate_financial_summary(
        self,
        ocr_result: Dict[str, Any],
        categorized_result: Dict[str, Any],
        forecast_result: Dict[str, Any],
        anomaly_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generates a human-friendly summary of the combined financial analysis using Gemini.

        Args:
            ocr_result (Dict[str, Any]): The result from process_document_ocr.
            categorized_result (Dict[str, Any]): The result from categorize_expense.
            forecast_result (Dict[str, Any]): The result from forecast_burn.
            anomaly_result (Dict[str, Any]): The result from detect_anomalies.

        Returns:
            Dict[str, Any]: Containing the 'summary' or an 'error'.
        """
        print("\nGenerating financial summary using Gemini...")
        try:
            # --- Prepare combined data for the prompt ---
            summary_input_text = "Financial Analysis Summary:\n\n"

            # Add OCR details
            if ocr_result.get("status") == "success" and ocr_result.get("structured_data"):
                summary_input_text += "== Document Details ==\n"
                summary_input_text += json.dumps(ocr_result["structured_data"], indent=2) + "\n\n"
            elif ocr_result.get("error"):
                 summary_input_text += f"== Document Processing Error ==\n{ocr_result.get('error')}\nRaw Text (if available): {ocr_result.get('raw_text', 'N/A')}\n\n"
            else:
                summary_input_text += "== Document Details ==\nNo specific details extracted or OCR failed.\n\n"

            # Add Categorization details
            if categorized_result.get("status") == "success" and categorized_result.get("categorized_expense"):
                # Only add category if not already fully included in OCR dump
                category = categorized_result["categorized_expense"].get("category")
                if category:
                     summary_input_text += f"== Expense Category ==\nCategory: {category}\n\n"
            elif categorized_result.get("error"):
                 summary_input_text += f"== Categorization Error ==\n{categorized_result.get('error')}\n\n"

            # Add Forecasting details
            if forecast_result.get("status") == "success":
                 summary_input_text += f"== Financial Forecast (Based on provided history) ==\n"
                 summary_input_text += f"Analysis: {forecast_result.get('analysis', 'N/A')}\n"
                 summary_input_text += f"Estimated Monthly Burn: {forecast_result.get('estimated_monthly_burn', 'N/A')}\n"
                 summary_input_text += f"Estimated Runway (Months): {forecast_result.get('runway_months', 'N/A')}\n\n"
            elif forecast_result.get("error"):
                 summary_input_text += f"== Forecasting Error/Result ==\n{forecast_result.get('error', forecast_result.get('raw_analysis', 'N/A'))}\n\n"

            # Add Anomaly details
            if anomaly_result.get("status") == "success":
                 anomalies = anomaly_result.get("anomalies", [])
                 if anomalies:
                      summary_input_text += f"== Potential Anomalies Detected ==\n"
                      for anom in anomalies:
                           summary_input_text += f"- Type: {anom.get('type', 'N/A')}, Details: {anom.get('details', 'N/A')}\n"
                      summary_input_text += "\n"
                 else:
                      summary_input_text += "== Potential Anomalies Detected ==\nNo specific anomalies flagged in the provided expense list.\n\n"
            elif anomaly_result.get("error"):
                 summary_input_text += f"== Anomaly Detection Error/Result ==\n{anomaly_result.get('error', anomaly_result.get('raw_findings', 'N/A'))}\n\n"

            # --- Create the summary prompt ---
            prompt = [
                "Synthesize the following financial data points into a concise, human-friendly summary. ",
                "Focus on the key insights from the document, its category, the forecast, and any anomalies. ",
                "Keep it brief and easy to understand for a non-accountant.\n\n",
                "Data:\n------\n",
                summary_input_text,
                "------\nSummary:"
            ]

            # --- Call Gemini ---
            summary_text = self._call_gemini(prompt).strip()

            # Check if the response was an error JSON from _call_gemini
            try:
                error_check = json.loads(summary_text)
                if isinstance(error_check, dict) and "error" in error_check:
                    return error_check # Forward the error
            except json.JSONDecodeError:
                pass # It's likely the actual summary string

            return {"summary": summary_text, "status": "success"}

        except Exception as e:
            print(f"Error generating financial summary: {e}")
            return {"error": f"An unexpected error occurred during summary generation: {str(e)}", "status": "error"}

    def get_tools(self) -> List[FunctionTool]:
        """
        Returns a list of FinSight tools.
        """
        return [
            FunctionTool(self.process_document_ocr),
            FunctionTool(self.categorize_expense),
            FunctionTool(self.forecast_burn),
            FunctionTool(self.detect_anomalies),
            FunctionTool(self.generate_financial_summary),
        ]

# Create individual function tools directly, assuming initialization works
# Instantiate the toolkit (and thus the client)
finsight_toolkit = FinSightTool()
process_document_ocr_tool = FunctionTool(finsight_toolkit.process_document_ocr)
categorize_expense_tool = FunctionTool(finsight_toolkit.categorize_expense)
forecast_burn_tool = FunctionTool(finsight_toolkit.forecast_burn)
detect_anomalies_tool = FunctionTool(finsight_toolkit.detect_anomalies)
generate_financial_summary_tool = FunctionTool(finsight_toolkit.generate_financial_summary)

def format_results_to_markdown(
    pdf_input_source: str,
    ocr_result: Dict[str, Any],
    categorized_result: Dict[str, Any],
    forecast_result: Dict[str, Any],
    anomaly_result: Dict[str, Any],
    summary_result: Dict[str, Any]
) -> str:
    """Formats the collected results into a Markdown string."""
    md_string = f"# Financial Analysis Report for: `{pdf_input_source}`\n\n"

    # --- Final Summary ---
    md_string += "## Overall Summary\n\n"
    if summary_result.get("status") == "success":
        md_string += summary_result.get("summary", "No summary generated.") + "\n"
    elif summary_result.get("error"):
        md_string += f"**Error generating summary:** {summary_result.get('error')}\n"
    else:
        md_string += "Summary was not generated (likely due to previous step failures).\n"
    md_string += "\n---\n\n"

    # --- Detailed Findings ---
    md_string += "## Detailed Findings\n\n"

    # OCR Details
    md_string += "### Document Content (OCR)\n"
    if ocr_result.get("status") == "success" and ocr_result.get("structured_data"):
        md_string += "```json\n"
        md_string += json.dumps(ocr_result["structured_data"], indent=2) + "\n"
        md_string += "```\n"
    elif ocr_result.get("error"):
        md_string += f"**Error:** {ocr_result.get('error')}\n"
        if ocr_result.get('raw_text'):
             md_string += f"Raw Text: `{ocr_result.get('raw_text')}`\n"
    else:
        md_string += "OCR processing did not run or failed.\n"
    md_string += "\n"

    # Categorization Details
    md_string += "### Expense Categorization\n"
    if categorized_result.get("status") == "success" and categorized_result.get("categorized_expense"):
        category = categorized_result["categorized_expense"].get("category")
        md_string += f"**Category:** {category}\n"
    elif categorized_result.get("status") == "skipped":
         md_string += "Categorization skipped (likely no data from OCR).\n"
    elif categorized_result.get("error"):
        md_string += f"**Error:** {categorized_result.get('error')}\n"
    else:
        md_string += "Categorization did not run or failed.\n"
    md_string += "\n"

    # Forecast Details
    md_string += "### Financial Forecast (Based on Test History)\n"
    if forecast_result.get("status") == "success":
        md_string += f"**Analysis:** {forecast_result.get('analysis', 'N/A')}\n"
        md_string += f"**Estimated Monthly Burn:** {forecast_result.get('estimated_monthly_burn', 'N/A')}\n"
        md_string += f"**Estimated Runway (Months):** {forecast_result.get('runway_months', 'N/A')}\n"
    elif forecast_result.get("error"):
        md_string += f"**Error:** {forecast_result.get('error')}\n"
        if forecast_result.get('raw_analysis'):
             md_string += f"Raw Analysis: `{forecast_result.get('raw_analysis')}`\n"
    else:
        md_string += "Forecasting did not run or failed.\n"
    md_string += "\n"

    # Anomaly Details
    md_string += "### Anomaly Detection (Based on Test History)\n"
    if anomaly_result.get("status") == "success":
        anomalies = anomaly_result.get("anomalies", [])
        if anomalies:
            md_string += "**Potential Anomalies Found:**\n"
            for anom in anomalies:
                md_string += f"- **Type:** {anom.get('type', 'N/A')}\n"
                md_string += f"  **Details:** {anom.get('details', 'N/A')}\n"
                # Optionally include relevant data if needed
                # md_string += f"  Data: `{json.dumps(anom.get('relevant_expense_data', {}))}`\n"
        else:
            md_string += "No specific anomalies flagged in the provided expense list.\n"
    elif anomaly_result.get("error"):
        md_string += f"**Error:** {anomaly_result.get('error')}\n"
        if anomaly_result.get('raw_findings'):
             md_string += f"Raw Findings: `{anomaly_result.get('raw_findings')}`\n"
    else:
        md_string += "Anomaly detection did not run or failed.\n"
    md_string += "\n"

    return md_string

def main():
    """Main function to test FinSightTool and save results to Markdown."""
    if len(sys.argv) < 2:
        print("Usage: python fin_sight.py <pdf_path_or_url> [output_markdown_file]")
        print("Example (local): python fin_sight.py /path/to/invoice.pdf report.md")
        print("Example (URL): python fin_sight.py https://example.com/invoice.pdf") # Defaults to financial_summary.md
        return

    pdf_input = sys.argv[1]
    # Use provided output file or default
    output_md_file = sys.argv[2] if len(sys.argv) > 2 else "financial_summary.md"

    mime_type = "application/pdf" # Assuming PDF input for this test
    doc_bytes = None

    print(f"Attempting to process: {pdf_input}")
    print(f"Output will be saved to: {output_md_file}")

    # Check if input is a URL
    if pdf_input.startswith('http://') or pdf_input.startswith('https://'):
        if not requests:
            print("Error: 'requests' library is required to fetch URLs.")
            return
        try:
            response = requests.get(pdf_input, timeout=30) # Added timeout
            response.raise_for_status() # Raise an exception for bad status codes (4xx or 5xx)
            doc_bytes = response.content
            print(f"Successfully downloaded content from URL.")
        except requests.exceptions.RequestException as e:
            print(f"Error fetching URL: {e}")
            return
    # Assume it's a local file path
    else:
        try:
            with open(pdf_input, "rb") as f:
                doc_bytes = f.read()
            print(f"Successfully read content from local file.")
        except FileNotFoundError:
            print(f"Error: File not found at {pdf_input}")
            return
        except IOError as e:
            print(f"Error reading file: {e}")
            return

    if not doc_bytes:
        print("Error: Could not retrieve document content.")
        return

    # Encode the bytes to base64
    doc_base64 = base64.b64encode(doc_bytes).decode('utf-8')

    # Instantiate the tool (assuming GOOGLE_API_KEY is set)
    try:
        tool = FinSightTool()
    except Exception as e:
        print(f"Error initializing FinSightTool (check API key?): {e}")
        return

    # Initialize results dictionaries
    ocr_result = {}
    categorized_result = {}
    forecast_result = {}
    anomaly_result = {}
    summary_result = {}

    # --- Run Tool Chain ---
    print("\n--- Running Analysis Chain ---")
    ocr_result = tool.process_document_ocr(document_base64=doc_base64, mime_type=mime_type)
    print(f"OCR Status: {ocr_result.get('status', 'unknown')}")

    if ocr_result.get("status") == "success":
        extracted_data = ocr_result.get("structured_data", {})
        if extracted_data:
            categorized_result = tool.categorize_expense(extracted_data)
            print(f"Categorization Status: {categorized_result.get('status', 'unknown')}")
        else:
            print("Skipping categorization (no structured data from OCR).")
            categorized_result = {"status": "skipped"}

        historical = [
            {"vendor": "Past Vendor A", "date": "2023-12-01", "total_amount": 150.00, "currency": "USD"},
            {"vendor": "Past Vendor B", "date": "2024-01-15", "total_amount": 85.50, "currency": "USD"},
        ]
        if extracted_data and isinstance(extracted_data.get("total_amount"), (int, float)):
             current_expense_for_history = {
                 "vendor": extracted_data.get("vendor"),
                 "date": extracted_data.get("date"),
                 "total_amount": extracted_data.get("total_amount"),
                 "currency": extracted_data.get("currency"),
                 "line_items": extracted_data.get("line_items")
             }
             historical.append(current_expense_for_history)

        forecast_result = tool.forecast_burn(historical, current_cash=50000)
        print(f"Forecast Status: {forecast_result.get('status', 'unknown')}")
        anomaly_result = tool.detect_anomalies(historical)
        print(f"Anomaly Detection Status: {anomaly_result.get('status', 'unknown')}")

        # Generate summary using all available results (even if some failed)
        summary_result = tool.generate_financial_summary(
            ocr_result,
            categorized_result,
            forecast_result,
            anomaly_result
        )
        print(f"Summary Generation Status: {summary_result.get('status', 'unknown')}")
    else:
        print("Skipping further analysis due to OCR failure.")
        # Still attempt to generate a summary indicating the OCR failure
        summary_result = tool.generate_financial_summary(
             ocr_result, {}, {}, {}
        )
        print(f"Summary Generation Status (OCR Failed): {summary_result.get('status', 'unknown')}")


    # --- Format and Save Markdown Report ---
    print(f"\n--- Generating Markdown Report --- ")
    markdown_content = format_results_to_markdown(
        pdf_input,
        ocr_result,
        categorized_result,
        forecast_result,
        anomaly_result,
        summary_result
    )

    try:
        with open(output_md_file, "w", encoding="utf-8") as f:
            f.write(markdown_content)
        print(f"Successfully saved Markdown report to: {output_md_file}")
    except IOError as e:
        print(f"Error writing Markdown file: {e}")


if __name__ == "__main__":
     main()


