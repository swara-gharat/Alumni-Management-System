# def is_valid_batch(batch):
#     if str(batch).isdigit():
#         year = int(batch)
#         return 1950 <= year <= 2026
#     return False

#AI-REFACTORING

def is_valid_batch(batch):
    try:
        year = int(batch)

        if 1950 <= year <= 2026:
            return True

        return False

    except (ValueError, TypeError):
        return False