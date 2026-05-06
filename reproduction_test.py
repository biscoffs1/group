import asyncio
import os
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(f"file://{os.getcwd()}/group.html")

        print("Adding items...")
        await page.evaluate("""() => {
            items = ["item1", "item2", "item3"];
            groupLimit = 6;
            rebuildGroups();
        }""")

        # Initial state: 1 group with 3 items.

        print("Testing setting group limit to 0...")
        await page.fill('#groupLimitInput', '0')
        # Trigger blur to ensure change event
        await page.evaluate("document.getElementById('groupLimitInput').blur()")

        # Wait a bit for JS to run
        await asyncio.sleep(0.5)

        limit_val = await page.input_value('#groupLimitInput')
        print(f"Group limit input value: {limit_val}")

        # Verify page is responsive
        await page.evaluate("1+1")
        print("Page remains responsive.")

        # current state should be 3 groups (since limit is 1)
        count = await page.evaluate("groups.length")
        print(f"Groups count with limit 1: {count}")

        # Add empty custom group
        print("Adding empty custom group...")
        await page.evaluate("""() => {
            groups.push({name: 'Empty Custom', items: [], isCustom: true});
            render();
        }""")

        count_with_empty = await page.evaluate("groups.length")
        print(f"Groups count with empty custom: {count_with_empty}")

        # Click "Delete Empty Groups"
        print("Clicking 'Delete Empty Groups'...")
        await page.click("button:has-text('Delete Empty Groups')")

        final_count = await page.evaluate("groups.length")
        print(f"Final groups count: {final_count}")

        if final_count == count:
            print("SUCCESS: Empty group deleted.")
        else:
            print(f"FAILURE: Expected {count} groups, got {final_count}")

        # Test individual group delete
        print("Testing individual group delete...")
        # Handle confirm dialog
        page.on("dialog", lambda dialog: dialog.accept())

        # Click the delete button of the first group
        # Each group has a header with a plus, title, and delete-btn.
        await page.click(".group-header .delete-btn")

        after_del_count = await page.evaluate("groups.length")
        print(f"Groups after deleting one: {after_del_count}")

        if after_del_count == final_count - 1:
             print("SUCCESS: Individual group deleted.")
        else:
             print("FAILURE: Individual group NOT deleted.")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
