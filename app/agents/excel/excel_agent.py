from pathlib import Path
from datetime import datetime
from typing import Any
import re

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
            },
            {
                "id": "clean_whitespace",
                "name": "Clean Whitespace",
                "description": "Removes unnecessary spaces from text cells."
            },
            {
                "id": "standardize_column_names",
                "name": "Standardize Column Names",
                "description": "Converts column names into clean, consistent snake_case format."
            },
            {
                "id": "remove_unnecessary_characters",
                "name": "Remove Unnecessary Characters",
                "description": "Removes unwanted special characters from text cells."
            },
            {
                "id": "convert_data_types",
                "name": "Convert Data Types",
                "description": "Converts selected Excel columns into specified data types."
            },
            {
                "id": "filter_rows",
                "name": "Filter Rows",
                "description": "Filters Excel records using one or more conditions."
            },
            {
                "id": "sort_rows",
                "name": "Sort Rows",
                "description": "Sorts Excel records by one or more columns."
            },
            {
                "id": "merge_files",
                "name": "Merge Excel Files",
                "description": "Combines multiple Excel files into one consolidated workbook."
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
            "remove_empty_rows_columns",
            "clean_whitespace",
            "standardize_column_names",
            "remove_unnecessary_characters",
            "convert_data_types",
            "filter_rows",
            "sort_rows",
            "merge_files"
        ]

        if operation not in supported_operations:
            raise ValueError(
                f"Unsupported Excel operation: {operation}"
            )

        output_dir = Path("storage/outputs")
        output_dir.mkdir(parents=True, exist_ok=True)

        output_files = []

        # OPERATION 10: MERGE EXCEL FILES
        # This operation processes all input files together and creates one output.
        if operation == "merge_files":

            if len(input_files) < 2:
                raise ValueError(
                    "At least two Excel files are required for merging."
                )

            dataframes = []

            include_source_file = options.get("include_source_file", True)
            if not isinstance(include_source_file, bool):
                raise ValueError(
                    "'include_source_file' must be either True or False."
                )

            for input_file in input_files:

                dataframe = pd.read_excel(input_file)

                if include_source_file:
                    dataframe["source_file"] = input_file.name

                dataframes.append(dataframe)

            merged_dataframe = pd.concat(
                dataframes,
                ignore_index=True,
                sort=False
            )

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            output_name = f"merged_excel_{timestamp}.xlsx"
            output_path = output_dir / output_name

            merged_dataframe.to_excel(
                output_path,
                index=False
            )

            return AgentResult(
                success=True,
                message="Excel files merged successfully.",
                output_files=[str(output_path)],
                metadata={
                    "files_merged": len(input_files),
                    "total_rows": len(merged_dataframe),
                    "total_columns": len(merged_dataframe.columns),
                    "source_file_column_added": include_source_file,
                    "merged_columns": [
                        str(column) for column in merged_dataframe.columns
                    ]
                }
            )

        total_rows_before = 0
        total_rows_after = 0
        total_changes = 0
        total_unresolved = 0

        total_empty_rows_removed = 0
        total_empty_columns_removed = 0
        total_whitespace_cells_cleaned = 0
        total_column_names_changed = 0
        total_unnecessary_characters_removed = 0

        total_values_converted = 0
        total_columns_converted = 0
        total_rows_filtered = 0
        total_rows_repositioned = 0

        sort_columns_used = []
        sort_directions_used = []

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

                dataframe = dataframe.dropna(
                    axis=0,
                    how="all"
                )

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

            # OPERATION 4: CLEAN WHITESPACE
            elif operation == "clean_whitespace":

                changes = 0

                for column in dataframe.columns:

                    if not (
                        pd.api.types.is_object_dtype(dataframe[column])
                        or pd.api.types.is_string_dtype(dataframe[column])
                    ):
                        continue

                    original_values = dataframe[column]

                    cleaned_values = original_values.map(
                        lambda value: (
                            re.sub(r"\s+", " ", value).strip()
                            if isinstance(value, str)
                            else value
                        )
                    )

                    modified_cells = int(
                        (
                            original_values.notna()
                            & original_values.ne(cleaned_values)
                        ).sum()
                    )

                    changes += modified_cells
                    dataframe[column] = cleaned_values

                total_whitespace_cells_cleaned += changes

            # OPERATION 5: STANDARDIZE COLUMN NAMES
            elif operation == "standardize_column_names":

                original_columns = list(dataframe.columns)

                standardized_columns = []
                used_names = set()

                for column in original_columns:

                    column_name = str(column).lower().strip()

                    column_name = re.sub(
                        r"[\s-]+",
                        "_",
                        column_name
                    )

                    column_name = re.sub(
                        r"[^a-z0-9_]",
                        "",
                        column_name
                    )

                    column_name = re.sub(
                        r"_+",
                        "_",
                        column_name
                    )

                    column_name = column_name.strip("_")

                    if not column_name:
                        column_name = "column"

                    base_name = column_name
                    counter = 2

                    while column_name in used_names:

                        column_name = f"{base_name}_{counter}"
                        counter += 1

                    used_names.add(column_name)
                    standardized_columns.append(column_name)

                dataframe.columns = standardized_columns

                changes = sum(
                    str(original) != standardized
                    for original, standardized in zip(
                        original_columns,
                        standardized_columns
                    )
                )

                total_column_names_changed += changes

            # OPERATION 6: REMOVE UNNECESSARY CHARACTERS
            elif operation == "remove_unnecessary_characters":

                changes = 0

                for column in dataframe.columns:

                    if not (
                        pd.api.types.is_object_dtype(dataframe[column])
                        or pd.api.types.is_string_dtype(dataframe[column])
                    ):
                        continue

                    original_values = dataframe[column]

                    cleaned_values = original_values.map(
                        lambda value: (
                            re.sub(
                                r"[^\w\s.-]",
                                "",
                                value
                            )
                            if isinstance(value, str)
                            else value
                        )
                    )

                    modified_cells = int(
                        (
                            original_values.notna()
                            & original_values.ne(cleaned_values)
                        ).sum()
                    )

                    changes += modified_cells
                    dataframe[column] = cleaned_values

                total_unnecessary_characters_removed += changes

            # OPERATION 7: CONVERT DATA TYPES
            elif operation == "convert_data_types":

                conversions = options.get("conversions")

                if not isinstance(conversions, dict) or not conversions:
                    raise ValueError(
                        "Provide column conversions using the 'conversions' option."
                    )

                allowed_types = {
                    "text",
                    "integer",
                    "float",
                    "date",
                    "boolean"
                }

                converted_columns = {}
                columns_converted_this_file = 0
                values_converted_this_file = 0

                for column, target_type in conversions.items():

                    if column not in dataframe.columns:
                        raise ValueError(
                            f"Column not found: {column}"
                        )

                    if target_type not in allowed_types:
                        raise ValueError(
                            f"Unsupported data type '{target_type}' "
                            f"for column '{column}'."
                        )

                    original_values = dataframe[column]
                    non_missing = original_values.notna()

                    if target_type == "text":

                        converted = original_values.astype("string")

                    elif target_type in ["integer", "float"]:

                        numeric_values = pd.to_numeric(
                            original_values,
                            errors="coerce"
                        )

                        invalid_mask = (
                            non_missing
                            & numeric_values.isna()
                        )

                        if target_type == "integer":

                            fractional_mask = (
                                non_missing
                                & numeric_values.notna()
                                & (numeric_values % 1 != 0)
                            )

                            invalid_mask = (
                                invalid_mask | fractional_mask
                            )

                        if invalid_mask.any():

                            invalid_values = (
                                original_values[invalid_mask]
                                .head(10)
                                .tolist()
                            )

                            raise ValueError(
                                f"Cannot convert column '{column}' "
                                f"to {target_type}. Invalid values: "
                                f"{invalid_values}"
                            )

                        if target_type == "integer":

                            converted = numeric_values.astype("Int64")

                        else:

                            converted = numeric_values.astype("float64")

                    elif target_type == "date":

                        date_format = options.get("date_format")

                        if date_format:

                            converted = pd.to_datetime(
                                original_values,
                                format=date_format,
                                errors="coerce"
                            )

                        else:

                            converted = pd.to_datetime(
                                original_values,
                                errors="coerce",
                                dayfirst=True
                            )

                        invalid_mask = (
                            non_missing
                            & converted.isna()
                        )

                        if invalid_mask.any():

                            invalid_values = (
                                original_values[invalid_mask]
                                .head(10)
                                .tolist()
                            )

                            raise ValueError(
                                f"Cannot convert column '{column}' "
                                f"to date. Invalid values: {invalid_values}"
                            )

                    else:

                        boolean_mapping = {
                            "true": True,
                            "false": False,
                            "yes": True,
                            "no": False,
                            "y": True,
                            "n": False,
                            "1": True,
                            "0": False
                        }

                        normalized_values = (
                            original_values
                            .astype("string")
                            .str.strip()
                            .str.lower()
                        )

                        converted = normalized_values.map(
                            boolean_mapping
                        ).astype("boolean")

                        invalid_mask = (
                            non_missing
                            & converted.isna()
                        )

                        if invalid_mask.any():

                            invalid_values = (
                                original_values[invalid_mask]
                                .head(10)
                                .tolist()
                            )

                            raise ValueError(
                                f"Cannot convert column '{column}' "
                                f"to boolean. Invalid values: "
                                f"{invalid_values}"
                            )

                    converted_columns[column] = converted

                for column, converted in converted_columns.items():

                    dataframe[column] = converted

                    values_converted_this_file += int(
                        converted.notna().sum()
                    )

                    columns_converted_this_file += 1

                total_values_converted += values_converted_this_file
                total_columns_converted += columns_converted_this_file

                changes = columns_converted_this_file

            # OPERATION 8: FILTER ROWS
            elif operation == "filter_rows":

                conditions = options.get("conditions", [])
                logic = options.get("logic", "AND")

                if not isinstance(conditions, list) or not conditions:
                    raise ValueError(
                        "At least one filter condition is required."
                    )

                if not isinstance(logic, str):
                    raise ValueError(
                        "Filter logic must be AND or OR."
                    )

                logic = logic.upper()

                if logic not in ["AND", "OR"]:
                    raise ValueError(
                        "Filter logic must be AND or OR."
                    )

                valid_operators = {
                    "equals",
                    "not_equals",
                    "greater_than",
                    "less_than",
                    "greater_than_or_equal",
                    "less_than_or_equal",
                    "contains",
                    "not_contains",
                    "is_empty",
                    "is_not_empty"
                }

                condition_masks = []

                for condition in conditions:

                    if not isinstance(condition, dict):
                        raise ValueError(
                            "Each filter condition must be a dictionary."
                        )

                    column = condition.get("column")
                    operator = condition.get("operator")
                    value = condition.get("value")

                    if column not in dataframe.columns:
                        raise ValueError(
                            f"Column not found: {column}"
                        )

                    if operator not in valid_operators:
                        raise ValueError(
                            f"Unsupported filter operator: {operator}"
                        )

                    series = dataframe[column]

                    if operator == "is_empty":

                        mask = (
                            series.isna()
                            | series.astype("string").str.strip().eq("")
                        )

                    elif operator == "is_not_empty":

                        mask = (
                            series.notna()
                            & series.astype("string").str.strip().ne("")
                        )

                    elif operator in {
                        "greater_than",
                        "less_than",
                        "greater_than_or_equal",
                        "less_than_or_equal"
                    }:

                        numeric_series = pd.to_numeric(
                            series,
                            errors="coerce"
                        )

                        try:
                            numeric_value = float(value)
                        except (TypeError, ValueError):
                            raise ValueError(
                                f"Filter value for '{column}' must be numeric."
                            )

                        if operator == "greater_than":
                            mask = numeric_series > numeric_value

                        elif operator == "less_than":
                            mask = numeric_series < numeric_value

                        elif operator == "greater_than_or_equal":
                            mask = numeric_series >= numeric_value

                        else:
                            mask = numeric_series <= numeric_value

                    elif operator == "equals":

                        mask = series.eq(value)

                    elif operator == "not_equals":

                        mask = series.ne(value)

                    elif operator == "contains":

                        if value is None:
                            raise ValueError(
                                "A value is required for contains."
                            )

                        mask = series.astype("string").str.contains(
                            str(value),
                            case=False,
                            na=False,
                            regex=False
                        )

                    else:

                        if value is None:
                            raise ValueError(
                                "A value is required for not_contains."
                            )

                        mask = ~series.astype("string").str.contains(
                            str(value),
                            case=False,
                            na=False,
                            regex=False
                        )

                    condition_masks.append(mask.fillna(False))

                final_mask = condition_masks[0]

                for condition_mask in condition_masks[1:]:

                    if logic == "AND":
                        final_mask = final_mask & condition_mask
                    else:
                        final_mask = final_mask | condition_mask

                rows_before_filtering = len(dataframe)

                dataframe = dataframe.loc[final_mask].copy()

                changes = rows_before_filtering - len(dataframe)

                total_rows_filtered += changes

            # OPERATION 9: SORT ROWS
            elif operation == "sort_rows":

                sort_by = options.get("sort_by")

                if isinstance(sort_by, str):
                    sort_by = [sort_by]

                if not isinstance(sort_by, list) or not sort_by:
                    raise ValueError(
                        "Provide at least one column in 'sort_by'."
                    )

                if not all(
                    isinstance(column, str) and column.strip()
                    for column in sort_by
                ):
                    raise ValueError(
                        "Every sorting column must be a non-empty string."
                    )

                if len(set(sort_by)) != len(sort_by):
                    raise ValueError(
                        "Duplicate sorting columns are not allowed."
                    )

                for column in sort_by:
                    if column not in dataframe.columns:
                        raise ValueError(
                            f"Sorting column not found: {column}"
                        )

                ascending = options.get("ascending", True)

                if isinstance(ascending, bool):
                    ascending = [ascending] * len(sort_by)

                elif (
                    isinstance(ascending, list)
                    and len(ascending) == len(sort_by)
                    and all(isinstance(item, bool) for item in ascending)
                ):
                    pass

                else:
                    raise ValueError(
                        "'ascending' must be a boolean or a list of "
                        "booleans matching the sorting columns."
                    )

                na_position = options.get("na_position", "last")

                if na_position not in ["first", "last"]:
                    raise ValueError(
                        "'na_position' must be either 'first' or 'last'."
                    )

                original_order = dataframe.index.tolist()

                dataframe = dataframe.sort_values(
                    by=sort_by,
                    ascending=ascending,
                    na_position=na_position,
                    kind="mergesort"
                )

                new_order = dataframe.index.tolist()

                changes = sum(
                    original_index != sorted_index
                    for original_index, sorted_index in zip(
                        original_order,
                        new_order
                    )
                )

                total_rows_repositioned += changes

                sort_columns_used = sort_by
                sort_directions_used = [
                    "ascending" if direction else "descending"
                    for direction in ascending
                ]

            rows_after = len(dataframe)

            total_rows_after += rows_after
            total_changes += changes

            # GENERATE UNIQUE OUTPUT FILENAME
            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S_%f"
            )

            output_name = (
                f"{input_file.stem}_cleaned_{timestamp}.xlsx"
            )

            output_path = output_dir / output_name

            dataframe.to_excel(
                output_path,
                index=False
            )

            output_files.append(
                str(output_path)
            )

        # GENERATE OPERATION-SPECIFIC RESULTS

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

        elif operation == "remove_empty_rows_columns":

            message = "Empty rows and columns removed successfully."

            metadata = {
                "empty_rows_removed": total_empty_rows_removed,
                "empty_columns_removed": total_empty_columns_removed
            }

        elif operation == "clean_whitespace":

            message = "Whitespace cleaned successfully."

            metadata = {
                "whitespace_cells_cleaned": total_whitespace_cells_cleaned
            }

        elif operation == "standardize_column_names":

            message = "Column names standardized successfully."

            metadata = {
                "column_names_changed": total_column_names_changed
            }

        elif operation == "remove_unnecessary_characters":

            message = "Unnecessary characters removed successfully."

            metadata = {
                "cells_cleaned": total_unnecessary_characters_removed
            }

        elif operation == "convert_data_types":

            message = "Data types converted successfully."

            metadata = {
                "columns_converted": total_columns_converted,
                "non_missing_values_converted": total_values_converted
            }

        elif operation == "filter_rows":

            message = "Rows filtered successfully."

            metadata = {
                "rows_filtered": total_rows_filtered,
                "rows_remaining": total_rows_after
            }

        elif operation == "sort_rows":

            message = "Rows sorted successfully."

            metadata = {
                "sort_columns": sort_columns_used,
                "sort_directions": sort_directions_used,
                "rows_repositioned": total_rows_repositioned,
                "missing_values_position": options.get(
                    "na_position", "last"
                )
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