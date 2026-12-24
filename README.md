

## Tags (pull request 3 by Asha)
Tag any saved item and find items by tag (app/tags.py):

    from app.tags import add_tag, tags_of, find
    add_tag(7, "Urgent")      # -> ["urgent"]
    tags_of(7)                 # -> ["urgent"]
    find("urgent")             # -> ["7"]

Tags are the same in any case ("Urgent" = "urgent"), at most 10 per item.
