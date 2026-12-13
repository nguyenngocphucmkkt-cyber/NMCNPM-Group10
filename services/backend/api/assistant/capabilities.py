"""Single source of truth for actions connected to the assistant runtime."""
SUPPORTED_TASKS = frozenset({"SEARCH", "CREATE_ALBUM"})
CAPABILITY_DESCRIPTION = (
    "Supported tasks: SEARCH and CREATE_ALBUM (a new album containing photos). "
    "Creating empty albums, adding/removing photos in existing albums, renaming, deleting "
    "and fetching details are not connected to this assistant. Do not promise those actions."
)


def unsupported_message():
    return "Trợ lý hiện hỗ trợ tìm ảnh và tạo album từ ảnh. Chức năng bạn yêu cầu chưa được hỗ trợ."
