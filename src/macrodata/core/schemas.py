from typing import Any

from pydantic import BaseModel, Field


class ChapterConfig(BaseModel):
    chapter_id: str
    title_cn: str
    title_en: str = ""
    status: str = "placeholder"
    note_path: str
    indicator_config: str
    data_format_config: str
    description: str = ""


class FieldConfig(BaseModel):
    field_name: str
    field_name_cn: str = ""
    dtype: str = ""
    unit: str = ""
    description: str = ""
    required: bool = False


class IndicatorConfig(BaseModel):
    indicator_id: str
    chapter_id: str
    name_cn: str
    name_en: str = ""
    category: str = ""
    subcategory: str = ""
    source_id: str = ""
    source_name: str = ""
    source_url: str = ""
    data_table_name: str = ""
    frequency: str = ""
    unit: str = ""
    geographic_scope: str = ""
    dimensions: list[Any] = Field(default_factory=list)
    start_period: str = ""
    end_period: str = ""
    update_frequency: str = ""
    expected_release_time: str = ""
    update_rule_id: str = ""
    raw_data_format: str = ""
    processed_data_format: str = ""
    storage_raw: str = ""
    storage_processed: str = ""
    storage_warehouse: str = ""
    fields: list[FieldConfig] = Field(default_factory=list)
    transformations: list[Any] = Field(default_factory=list)
    notes: str = ""
    status: str = "placeholder"


class SourceConfig(BaseModel):
    source_id: str
    source_name_cn: str
    source_name_en: str = ""
    institution: str = ""
    website: str = ""
    data_portal_url: str = ""
    api_available: bool | None = None
    download_available: bool | None = None
    manual_download_required: bool | None = None
    data_formats: list[Any] = Field(default_factory=list)
    update_frequency: str = ""
    access_notes: str = ""
    crawler_status: str = "not_implemented"
    legal_notes: str = ""
    remarks: str = ""


class DataFormatConfig(BaseModel):
    format_id: str
    chapter_id: str
    source_id: str
    indicator_ids: list[str] = Field(default_factory=list)
    file_type: str = ""
    encoding: str = ""
    sheet_name: str = ""
    header_rows: list[Any] = Field(default_factory=list)
    time_column: str = ""
    value_columns: list[Any] = Field(default_factory=list)
    dimension_columns: list[Any] = Field(default_factory=list)
    unit_columns: list[Any] = Field(default_factory=list)
    missing_value_rules: str = ""
    notes: str = ""


class ReleaseRuleConfig(BaseModel):
    update_rule_id: str
    name: str
    frequency: str = ""
    expected_months: list[Any] = Field(default_factory=list)
    expected_days: list[Any] = Field(default_factory=list)
    expected_time_lag: str = ""
    source_id: str = ""
    check_method: str = ""
    notes: str = ""
    status: str = "placeholder"
