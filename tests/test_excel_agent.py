
from pathlib import Path

import pandas as pd
import pytest

from app.agents.excel.excel_agent import ExcelAgent


# ============================================================
# FIXTURES AND HELPERS
# ============================================================

@pytest.fixture
def agent():
    return ExcelAgent()


@pytest.fixture
def test_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


def create_excel(directory, filename, data):
    file_path = directory / filename
    pd.DataFrame(data).to_excel(file_path, index=False)
    return file_path


def read_output(result):
    assert result.success is True
    assert len(result.output_files) == 1

    output_path = Path(result.output_files[0])
    assert output_path.exists()

    return pd.read_excel(output_path)


# ============================================================
# 1. REMOVE DUPLICATES
# ============================================================

def test_remove_duplicates(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "duplicates.xlsx",
        {
            "Name": ["Rahul", "Priya", "Rahul", "Amit"],
            "Marks": [85, 90, 85, 75]
        }
    )

    result = agent.execute([file_path], "remove_duplicates")
    output = read_output(result)

    assert len(output) == 3
    assert result.metadata["duplicates_removed"] == 1


def test_remove_duplicates_from_empty_workbook(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "empty.xlsx",
        {"Name": [], "Marks": []}
    )

    result = agent.execute([file_path], "remove_duplicates")
    output = read_output(result)

    assert len(output) == 0
    assert output.columns.tolist() == ["Name", "Marks"]
    assert result.metadata["duplicates_removed"] == 0


# ============================================================
# 2. HANDLE MISSING VALUES
# ============================================================

def test_handle_missing_values_auto(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "missing_auto.xlsx",
        {
            "Name": ["Rahul", "Priya", "Amit", "Sneha"],
            "Age": [20, None, 24, 22]
        }
    )

    result = agent.execute(
        [file_path],
        "handle_missing_values",
        {"strategy": "auto"}
    )

    output = read_output(result)

    assert output["Age"].isna().sum() == 0
    assert result.metadata["unresolved_missing_values"] == 0


@pytest.mark.parametrize(
    "strategy, marks, expected_value",
    [
        ("mean", [10, 20, 30, None], 20.0),
        ("median", [10, 20, 30, None], 20.0),
        ("mode", [10, 10, 30, None], 10.0),
        ("custom", [10, 20, 30, None], 99.0)
    ]
)
def test_missing_value_strategies(
    agent, test_directory, strategy, marks, expected_value
):
    file_path = create_excel(
        test_directory,
        f"missing_{strategy}.xlsx",
        {
            "Student_ID": [1, 2, 3, 4],
            "Marks": marks
        }
    )

    options = {"strategy": strategy}

    if strategy == "custom":
        options["value"] = 99

    result = agent.execute(
        [file_path],
        "handle_missing_values",
        options
    )

    output = read_output(result)

    assert len(output) == 4
    assert output["Marks"].isna().sum() == 0
    assert output["Marks"].iloc[3] == expected_value


def test_missing_values_drop_rows(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "drop_missing.xlsx",
        {
            "Name": ["Rahul", "Priya", "Amit"],
            "Age": [21, None, 23]
        }
    )

    result = agent.execute(
        [file_path],
        "handle_missing_values",
        {"strategy": "drop_rows"}
    )

    output = read_output(result)

    assert len(output) == 2
    assert output["Age"].isna().sum() == 0


def test_custom_missing_value_requires_value(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "custom_missing.xlsx",
        {"Age": [20, None, 22]}
    )

    with pytest.raises(
        ValueError,
        match="Custom strategy requires a value"
    ):
        agent.execute(
            [file_path],
            "handle_missing_values",
            {"strategy": "custom"}
        )


def test_unknown_missing_value_strategy(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "unknown_strategy.xlsx",
        {"Age": [20, None, 22]}
    )

    with pytest.raises(
        ValueError,
        match="Unknown missing-value strategy"
    ):
        agent.execute(
            [file_path],
            "handle_missing_values",
            {"strategy": "random"}
        )


def test_ambiguous_missing_values_remain_unresolved(
    agent, test_directory
):
    file_path = create_excel(
        test_directory,
        "ambiguous_missing.xlsx",
        {
            "Student_ID": [1, 2, 3, 4, 5],
            "City": ["Pune", "Mumbai", "Pune", "Mumbai", None],
            "Age": [20, 22, 24, 26, None]
        }
    )

    result = agent.execute(
        [file_path],
        "handle_missing_values",
        {"strategy": "auto"}
    )

    output = read_output(result)

    assert len(output) == 5
    assert output["City"].isna().sum() == 1
    assert output["Age"].isna().sum() == 0
    assert output["Age"].iloc[4] == 23
    assert result.metadata["unresolved_missing_values"] == 1


def test_mean_rejects_categorical_column(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "categorical_mean.xlsx",
        {"City": ["Pune", None, "Mumbai"]}
    )

    with pytest.raises(
        ValueError,
        match="Mean strategy requires a numeric column"
    ):
        agent.execute(
            [file_path],
            "handle_missing_values",
            {"strategy": "mean"}
        )


# ============================================================
# 3. REMOVE EMPTY ROWS AND COLUMNS
# ============================================================

def test_remove_empty_rows_columns(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "empty_rows_columns.xlsx",
        {
            "Name": ["Rahul", None, "Priya"],
            "Age": [21, None, 22],
            "Empty": [None, None, None]
        }
    )

    result = agent.execute(
        [file_path],
        "remove_empty_rows_columns"
    )

    output = read_output(result)

    assert len(output) == 2
    assert "Empty" not in output.columns
    assert result.metadata["empty_rows_removed"] == 1
    assert result.metadata["empty_columns_removed"] == 1


# ============================================================
# 4. CLEAN WHITESPACE
# ============================================================

def test_clean_whitespace(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "whitespace.xlsx",
        {
            "Name": ["  Rahul  ", "Priya   Patil"],
            "City": [" Pune ", " New   Delhi "]
        }
    )

    result = agent.execute([file_path], "clean_whitespace")
    output = read_output(result)

    assert output["Name"].tolist() == ["Rahul", "Priya Patil"]
    assert output["City"].tolist() == ["Pune", "New Delhi"]


def test_clean_whitespace_preserves_missing_values(
    agent, test_directory
):
    file_path = create_excel(
        test_directory,
        "whitespace_missing.xlsx",
        {
            "Name": [" Rahul ", None, " Priya "],
            "Age": [20, 21, 22]
        }
    )

    result = agent.execute([file_path], "clean_whitespace")
    output = read_output(result)

    assert output["Name"].iloc[0] == "Rahul"
    assert pd.isna(output["Name"].iloc[1])
    assert output["Name"].iloc[2] == "Priya"


# ============================================================
# 5. STANDARDIZE COLUMN NAMES
# ============================================================

def test_standardize_column_names(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "column_names.xlsx",
        {
            "Student Name": ["Rahul"],
            "Course-Name": ["Python"],
            "Course Name": ["SQL"],
            "!!!": ["Test"]
        }
    )

    result = agent.execute(
        [file_path],
        "standardize_column_names"
    )

    output = read_output(result)

    assert output.columns.tolist() == [
        "student_name",
        "course_name",
        "course_name_2",
        "column"
    ]


# ============================================================
# 6. REMOVE UNNECESSARY CHARACTERS
# ============================================================

def test_remove_unnecessary_characters(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "characters.xlsx",
        {
            "Name": ["Rahul@123", "Priya!"],
            "City": ["Pune#", "Mumbai$"]
        }
    )

    result = agent.execute(
        [file_path],
        "remove_unnecessary_characters"
    )

    output = read_output(result)

    assert output["Name"].tolist() == ["Rahul123", "Priya"]
    assert output["City"].tolist() == ["Pune", "Mumbai"]


# ============================================================
# 7. CONVERT DATA TYPES
# ============================================================

def test_convert_data_types(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "data_types.xlsx",
        {
            "Age": ["21", "22", "23"],
            "Price": ["10.5", "20.5", "30.5"],
            "Active": ["yes", "no", "yes"]
        }
    )

    result = agent.execute(
        [file_path],
        "convert_data_types",
        {
            "conversions": {
                "Age": "integer",
                "Price": "float",
                "Active": "boolean"
            }
        }
    )

    output = read_output(result)

    assert output["Age"].tolist() == [21, 22, 23]
    assert output["Price"].tolist() == [10.5, 20.5, 30.5]
    assert output["Active"].tolist() == [True, False, True]


def test_convert_text_type(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "text_type.xlsx",
        {"Age": [21, 22, 23]}
    )

    result = agent.execute(
        [file_path],
        "convert_data_types",
        {"conversions": {"Age": "text"}}
    )

    output = read_output(result)

    assert output["Age"].astype(str).tolist() == ["21", "22", "23"]


def test_convert_date_type(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "date_type.xlsx",
        {
            "Joining_Date": [
                "15-01-2026",
                "20-02-2026"
            ]
        }
    )

    result = agent.execute(
        [file_path],
        "convert_data_types",
        {
            "conversions": {"Joining_Date": "date"},
            "date_format": "%d-%m-%Y"
        }
    )

    output = read_output(result)

    dates = pd.to_datetime(output["Joining_Date"])

    assert dates.iloc[0].day == 15
    assert dates.iloc[1].month == 2


def test_convert_invalid_integer_values(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "invalid_integer.xlsx",
        {"Age": ["21", "twenty", "23"]}
    )

    with pytest.raises(
        ValueError,
        match="Cannot convert column 'Age' to integer"
    ):
        agent.execute(
            [file_path],
            "convert_data_types",
            {"conversions": {"Age": "integer"}}
        )


def test_convert_invalid_date_values(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "invalid_dates.xlsx",
        {
            "Joining_Date": [
                "15-01-2026",
                "not-a-date",
                "20-02-2026"
            ]
        }
    )

    with pytest.raises(
        ValueError,
        match="Cannot convert column 'Joining_Date' to date"
    ):
        agent.execute(
            [file_path],
            "convert_data_types",
            {
                "conversions": {"Joining_Date": "date"},
                "date_format": "%d-%m-%Y"
            }
        )


def test_convert_invalid_boolean_values(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "invalid_boolean.xlsx",
        {"Active": ["yes", "maybe", "no"]}
    )

    with pytest.raises(
        ValueError,
        match="Cannot convert column 'Active' to boolean"
    ):
        agent.execute(
            [file_path],
            "convert_data_types",
            {"conversions": {"Active": "boolean"}}
        )


def test_convert_missing_column(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "missing_column.xlsx",
        {
            "Name": ["Rahul", "Priya"],
            "Age": [21, 22]
        }
    )

    with pytest.raises(
        ValueError,
        match="Column not found: Salary"
    ):
        agent.execute(
            [file_path],
            "convert_data_types",
            {"conversions": {"Salary": "integer"}}
        )


def test_convert_requires_conversions(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "no_conversions.xlsx",
        {"Age": [21, 22]}
    )

    with pytest.raises(
        ValueError,
        match="Provide column conversions"
    ):
        agent.execute(
            [file_path],
            "convert_data_types",
            {}
        )


def test_convert_rejects_unknown_type(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "unknown_type.xlsx",
        {"Age": [21, 22]}
    )

    with pytest.raises(
        ValueError,
        match="Unsupported data type"
    ):
        agent.execute(
            [file_path],
            "convert_data_types",
            {"conversions": {"Age": "currency"}}
        )


# ============================================================
# 8. FILTER ROWS
# ============================================================

def test_filter_rows_and(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "filter_and.xlsx",
        {
            "Name": ["Rahul", "Priya", "Amit", "Sneha"],
            "Marks": [85, 45, 78, 60],
            "Age": [21, 22, 23, 20]
        }
    )

    result = agent.execute(
        [file_path],
        "filter_rows",
        {
            "conditions": [
                {
                    "column": "Marks",
                    "operator": "greater_than",
                    "value": 60
                },
                {
                    "column": "Age",
                    "operator": "greater_than_or_equal",
                    "value": 21
                }
            ],
            "logic": "AND"
        }
    )

    output = read_output(result)

    assert output["Name"].tolist() == ["Rahul", "Amit"]


def test_filter_rows_or(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "filter_or.xlsx",
        {
            "Name": ["Rahul", "Priya", "Amit"],
            "Marks": [85, 45, 78]
        }
    )

    result = agent.execute(
        [file_path],
        "filter_rows",
        {
            "conditions": [
                {
                    "column": "Marks",
                    "operator": "greater_than",
                    "value": 80
                },
                {
                    "column": "Marks",
                    "operator": "less_than",
                    "value": 50
                }
            ],
            "logic": "OR"
        }
    )

    output = read_output(result)

    assert output["Name"].tolist() == ["Rahul", "Priya"]


@pytest.mark.parametrize(
    "operator, value, expected",
    [
        ("greater_than", 20, ["Amit"]),
        ("less_than", 20, ["Rahul"]),
        ("greater_than_or_equal", 20, ["Priya", "Amit"]),
        ("less_than_or_equal", 20, ["Rahul", "Priya"]),
        ("equals", "Rahul", ["Rahul"]),
        ("not_equals", "Rahul", ["Priya", "Amit"]),
        ("contains", "mit", ["Amit"]),
        ("not_contains", "mit", ["Rahul", "Priya"])
    ]
)
def test_filter_operators(
    agent, test_directory, operator, value, expected
):
    file_path = create_excel(
        test_directory,
        "filter_operators.xlsx",
        {
            "Name": ["Rahul", "Priya", "Amit"],
            "Marks": [10, 20, 30]
        }
    )

    column = "Marks" if operator in {
        "greater_than",
        "less_than",
        "greater_than_or_equal",
        "less_than_or_equal"
    } else "Name"

    result = agent.execute(
        [file_path],
        "filter_rows",
        {
            "conditions": [
                {
                    "column": column,
                    "operator": operator,
                    "value": value
                }
            ]
        }
    )

    output = read_output(result)

    assert output["Name"].tolist() == expected


def test_filter_empty_and_non_empty_values(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "filter_empty.xlsx",
        {
            "Name": ["Rahul", "Priya", "Amit"],
            "City": ["Pune", None, "Mumbai"]
        }
    )

    empty_result = agent.execute(
        [file_path],
        "filter_rows",
        {
            "conditions": [
                {
                    "column": "City",
                    "operator": "is_empty"
                }
            ]
        }
    )

    empty_output = read_output(empty_result)
    assert empty_output["Name"].tolist() == ["Priya"]

    non_empty_result = agent.execute(
        [file_path],
        "filter_rows",
        {
            "conditions": [
                {
                    "column": "City",
                    "operator": "is_not_empty"
                }
            ]
        }
    )

    non_empty_output = read_output(non_empty_result)
    assert non_empty_output["Name"].tolist() == ["Rahul", "Amit"]


def test_filter_missing_column(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "filter_missing.xlsx",
        {"Name": ["Rahul"], "Marks": [85]}
    )

    with pytest.raises(
        ValueError,
        match="Column not found: Salary"
    ):
        agent.execute(
            [file_path],
            "filter_rows",
            {
                "conditions": [
                    {
                        "column": "Salary",
                        "operator": "greater_than",
                        "value": 50000
                    }
                ]
            }
        )


def test_filter_requires_conditions(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "filter_no_conditions.xlsx",
        {"Name": ["Rahul"]}
    )

    with pytest.raises(
        ValueError,
        match="At least one filter condition"
    ):
        agent.execute(
            [file_path],
            "filter_rows",
            {"conditions": []}
        )


def test_filter_rejects_invalid_logic(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "filter_invalid_logic.xlsx",
        {"Marks": [85, 90]}
    )

    with pytest.raises(
        ValueError,
        match="Filter logic must be AND or OR"
    ):
        agent.execute(
            [file_path],
            "filter_rows",
            {
                "conditions": [
                    {
                        "column": "Marks",
                        "operator": "greater_than",
                        "value": 80
                    }
                ],
                "logic": "XOR"
            }
        )


# ============================================================
# 9. SORT ROWS
# ============================================================

def test_sort_rows_descending(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "sort_descending.xlsx",
        {
            "Name": ["Rahul", "Priya", "Amit"],
            "Marks": [85, 45, 92]
        }
    )

    result = agent.execute(
        [file_path],
        "sort_rows",
        {
            "sort_by": "Marks",
            "ascending": False
        }
    )

    output = read_output(result)

    assert output["Name"].tolist() == ["Amit", "Rahul", "Priya"]
    assert output["Marks"].tolist() == [92, 85, 45]


def test_sort_rows_multiple_columns(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "sort_multiple.xlsx",
        {
            "Department": ["IT", "HR", "IT", "HR"],
            "Name": ["Rahul", "Priya", "Amit", "Sneha"],
            "Marks": [85, 90, 75, 80]
        }
    )

    result = agent.execute(
        [file_path],
        "sort_rows",
        {
            "sort_by": ["Department", "Marks"],
            "ascending": [True, False]
        }
    )

    output = read_output(result)

    assert output["Name"].tolist() == [
        "Priya", "Sneha", "Rahul", "Amit"
    ]


def test_sort_missing_column(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "sort_missing.xlsx",
        {"Name": ["Rahul"], "Marks": [85]}
    )

    with pytest.raises(
        ValueError,
        match="Sorting column not found: Salary"
    ):
        agent.execute(
            [file_path],
            "sort_rows",
            {"sort_by": "Salary"}
        )


def test_sort_rejects_duplicate_columns(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "sort_duplicate_columns.xlsx",
        {"Marks": [85, 90]}
    )

    with pytest.raises(
        ValueError,
        match="Duplicate sorting columns"
    ):
        agent.execute(
            [file_path],
            "sort_rows",
            {"sort_by": ["Marks", "Marks"]}
        )


# ============================================================
# 10. MERGE EXCEL FILES
# ============================================================

def test_merge_files(agent, test_directory):
    file_one = create_excel(
        test_directory,
        "first.xlsx",
        {
            "Name": ["Rahul", "Priya"],
            "Marks": [85, 90]
        }
    )

    file_two = create_excel(
        test_directory,
        "second.xlsx",
        {
            "Name": ["Amit"],
            "Course": ["Python"]
        }
    )

    result = agent.execute(
        [file_one, file_two],
        "merge_files"
    )

    output = read_output(result)

    assert len(output) == 3
    assert "Name" in output.columns
    assert "Marks" in output.columns
    assert "Course" in output.columns
    assert "source_file" in output.columns
    assert result.metadata["files_merged"] == 2
    assert result.metadata["total_rows"] == 3


def test_merge_without_source_file_column(agent, test_directory):
    file_one = create_excel(
        test_directory,
        "first_no_source.xlsx",
        {"Name": ["Rahul"]}
    )

    file_two = create_excel(
        test_directory,
        "second_no_source.xlsx",
        {"Name": ["Priya"]}
    )

    result = agent.execute(
        [file_one, file_two],
        "merge_files",
        {"include_source_file": False}
    )

    output = read_output(result)

    assert len(output) == 2
    assert "source_file" not in output.columns
    assert result.metadata["source_file_column_added"] is False


def test_merge_requires_two_files(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "single.xlsx",
        {"Name": ["Rahul"]}
    )

    with pytest.raises(
        ValueError,
        match="At least two Excel files"
    ):
        agent.execute([file_path], "merge_files")


def test_merge_rejects_invalid_source_file_option(
    agent, test_directory
):
    file_one = create_excel(
        test_directory,
        "merge_one.xlsx",
        {"Name": ["Rahul"]}
    )

    file_two = create_excel(
        test_directory,
        "merge_two.xlsx",
        {"Name": ["Priya"]}
    )

    with pytest.raises(
        ValueError,
        match="include_source_file.*True or False"
    ):
        agent.execute(
            [file_one, file_two],
            "merge_files",
            {"include_source_file": "yes"}
        )


# ============================================================
# GENERAL VALIDATION AND ERROR HANDLING
# ============================================================

def test_unsupported_operation(agent, test_directory):
    file_path = create_excel(
        test_directory,
        "sample.xlsx",
        {"Name": ["Rahul"]}
    )

    with pytest.raises(
        ValueError,
        match="Unsupported Excel operation"
    ):
        agent.execute([file_path], "unknown_operation")


def test_missing_input_file(agent, test_directory):
    missing_file = test_directory / "does_not_exist.xlsx"

    with pytest.raises(FileNotFoundError):
        agent.execute(
            [missing_file],
            "remove_duplicates"
        )


def test_unsupported_file_extension(agent, test_directory):
    file_path = test_directory / "sample.csv"
    file_path.write_text("Name\nRahul")

    with pytest.raises(
        ValueError,
        match="Unsupported file format"
    ):
        agent.execute(
            [file_path],
            "remove_duplicates"
        )


def test_failed_conversion_does_not_create_output(
    agent, test_directory
):
    file_path = create_excel(
        test_directory,
        "failed_conversion.xlsx",
        {"Age": ["21", "twenty", "23"]}
    )

    with pytest.raises(ValueError):
        agent.execute(
            [file_path],
            "convert_data_types",
            {"conversions": {"Age": "integer"}}
        )

    output_directory = test_directory / "storage" / "outputs"

    if output_directory.exists():
        generated_files = list(output_directory.glob("*.xlsx"))
        assert generated_files == []
