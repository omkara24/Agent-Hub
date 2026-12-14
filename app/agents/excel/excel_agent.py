
from pathlib import Path
from datetime import datetime
from typing import Any

import pandas as pd

from app.agents.base.base_agent import BaseAgent, AgentResult


class ExcelAgent(BaseAgent):

    name = "Excel Automation Agent"
    description = "Automates Excel data cleaning and processing."
    category = "Excel"
    supported_extensions = (".xlsx",)

    def get_operations(self):
        return [
            {
                "id": "remove_duplicates",
                "name": "Remove Duplicate Rows",
                "description": "Finds and removes duplicate records."
            },
            {
                "id": "handle_missing_values",
                "name": "Handle Missing Values",
                "description": "Fills or removes missing values using selected strategies."
            },
            {
                "id": "remove_empty_rows_columns",
                "name": "Remove Empty Rows and Columns",
                "description": "Removes completely empty rows and columns."
            }
        ]

    def execute(
        self,
        input_files: list[Path],
        operation: str,
        options: dict[str, Any] | None = None
    ) -> AgentResult:

        self.validate_files(input_files)
        options = options or {}

        supported_operations = [
            "remove_duplicates",
            "handle_missing_values",
            "remove_empty_rows_columns"
        ]

        if operation not in supported_operations:
            raise ValueError(
                f"Unsupported Excel operation: {operation}"
            )

        output_dir = Path("storage/outputs")
        output_dir.mkdir(parents=True, exist_ok=True)

        output_files = []

        total_rows_before = 0
        total_rows_after = 0
        total_changes = 0
        total_unresolved = 0

        total_empty_rows_removed = 0
        total_empty_columns_removed = 0

        for input_file in input_files:

            dataframe = pd.read_excel(input_file)

            rows_before = len(dataframe)
            total_rows_before += rows_before

            # OPERATION 1: REMOVE DUPLICATES
            if operation == "remove_duplicates":

                dataframe = dataframe.drop_duplicates()

                changes = rows_before - len(dataframe)

            # OPERATION 2: HANDLE MISSING VALUES
            elif operation == "handle_missing_values":

                strategy = options.get("strategy", "auto")

                missing_before = int(
                    dataframe.isna().sum().sum()
                )

                if strategy == "drop_rows":

                    dataframe = dataframe.dropna()

                elif strategy in [
                    "mean",
                    "median",
                    "mode",
                    "auto"
                ]:

                    for column in dataframe.columns:

                        if dataframe[column].isna().sum() == 0:
                            continue

                        if strategy == "auto":

                            selected_strategy = (
                                "median"
                                if pd.api.types.is_numeric_dtype(
                                    dataframe[column]
                                )
                                else "mode"
                            )

                        else:

                            selected_strategy = strategy

                        if selected_strategy == "mean":

                            if not pd.api.types.is_numeric_dtype(
                                dataframe[column]
                            ):
                                raise ValueError(
                                    f"Mean strategy requires a numeric column: {column}"
                                )

                            fill_value = dataframe[column].mean()

                        elif selected_strategy == "median":

                            if not pd.api.types.is_numeric_dtype(
                                dataframe[column]
                            ):
                                raise ValueError(
                                    f"Median strategy requires a numeric column: {column}"
                                )

                            fill_value = dataframe[column].median()

                        else:

                            modes = dataframe[column].mode(
                                dropna=True
                            )

                            # Do not guess when multiple modes exist.
                            if len(modes) != 1:
                                continue

                            fill_value = modes.iloc[0]

                        if pd.notna(fill_value):

                            dataframe[column] = dataframe[column].fillna(
                                fill_value
                            )

                elif strategy == "custom":

                    if "value" not in options:
                        raise ValueError(
                            "Custom strategy requires a value option."
                        )

                    dataframe = dataframe.fillna(
                        options["value"]
                    )

                else:

                    raise ValueError(
                        f"Unknown missing-value strategy: {strategy}"
                    )

                missing_after = int(
                    dataframe.isna().sum().sum()
                )

                changes = missing_before - missing_after
                total_unresolved += missing_after

            # OPERATION 3: REMOVE EMPTY ROWS AND COLUMNS
            elif operation == "remove_empty_rows_columns":

                rows_before_cleaning = len(dataframe)
                columns_before_cleaning = len(dataframe.columns)

                # Remove rows where every cell is empty.
                dataframe = dataframe.dropna(
                    axis=0,
                    how="all"
                )

                # Remove columns where every cell is empty.
                dataframe = dataframe.dropna(
                    axis=1,
                    how="all"
                )

                removed_rows = (
                    rows_before_cleaning - len(dataframe)
                )

                removed_columns = (
                    columns_before_cleaning - len(dataframe.columns)
                )

                total_empty_rows_removed += removed_rows
                total_empty_columns_removed += removed_columns

                changes = removed_rows + removed_columns

            rows_after = len(dataframe)

            total_rows_after += rows_after
            total_changes += changes

            # Generate unique output filename.
            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S_%f"
            )

            output_name = (
                f"{input_file.stem}_cleaned_{timestamp}.xlsx"
            )

            output_path = output_dir / output_name

            # Save processed Excel file.
            dataframe.to_excel(
                output_path,
                index=False
            )

            output_files.append(
                str(output_path)
            )

        # Generate operation-specific messages and metadata.
        if operation == "remove_duplicates":

            message = "Duplicate records removed successfully."

            metadata = {
                "duplicates_removed": total_changes
            }

        elif operation == "handle_missing_values":

            message = "Missing values processed successfully."

            if total_unresolved > 0:
                message += (
                    f" {total_unresolved} missing values "
                    "could not be resolved safely."
                )

            metadata = {
                "missing_values_handled": total_changes,
                "unresolved_missing_values": total_unresolved
            }

        else:

            message = (
                "Empty rows and columns removed successfully."
            )

            metadata = {
                "empty_rows_removed": total_empty_rows_removed,
                "empty_columns_removed": total_empty_columns_removed
            }

        metadata.update({
            "files_processed": len(input_files),
            "rows_before": total_rows_before,
            "rows_after": total_rows_after
        })

        return AgentResult(
            success=True,
            message=message,
            output_files=output_files,
            metadata=metadata
        )
