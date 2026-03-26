import re
from dataclasses import dataclass

@dataclass
class TagContentResult:
    """
    A data class to represent the result of extracting tag content

    Attributes:
        content (List[str]): A list of strings containing the content found between the sepcified tags.
        found (bool): A flag indicating whether any content was found for the given tag
    """

    content: list[str]
    found: bool

def extract_tag_content(text:str, tag:str) -> TagContentResult:
    """
    Extract all contents enclosed by specified tags (e.g., <thought>, <response>, etc)
    Parameters:
        text (Str): The input string containing multiple potential tags
        tag (str): The name of the tag to search for (e.g, "thought", "response")
    """
    #Build the regex pattern dynamically to find multiple occurences of the tag
    tag_pattern = rf"<{tag}>\s*(.*?)\s*</{tag}>"

    #use findall to capture all content between the sepcified tag
    matched_content = re.findall(tag_pattern, text, re.DOTALL)

    return TagContentResult(
        content=[content.strip() for content in matched_content],
        found=bool(matched_content)
    )

