import os
import re
from uuid import uuid4

import pytest
from playwright.sync_api import expect, sync_playwright


BASE = os.getenv("BASE_URL", "http://127.0.0.1:8000")
HEADLESS = os.getenv("HEADLESS", "0").lower() in {"1", "true", "yes"}
SLOW_MO_MS = int(os.getenv("PLAYWRIGHT_SLOW_MO_MS", "500"))
TYPING_DELAY_MS = int(os.getenv("PLAYWRIGHT_TYPING_DELAY_MS", "0"))


@pytest.fixture
def page():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=HEADLESS,
            slow_mo=SLOW_MO_MS,
        )
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        yield page
        browser.close()


def enter_text(locator, value):
    if TYPING_DELAY_MS:
        locator.fill("")
        locator.press_sequentially(value, delay=TYPING_DELAY_MS)
    else:
        locator.fill(value)


def sign_in(page, username):
    page.goto(BASE)
    enter_text(page.get_by_label("Username"), username)
    enter_text(page.get_by_label("Password"), "FieldFlow123!")
    page.get_by_role("button", name="Sign in").click()
    expect(page.locator("#app")).to_be_visible()
    expect(page.locator("#page-title")).to_have_text("Dashboard")


def open_page(page, name):
    page.locator("#nav").get_by_role("button", name=name).click()
    expect(page.locator("#page-title")).to_have_text(name)
    expect(page.locator("#content .page-head h3")).to_be_visible()


def expect_toast(page, message):
    expect(page.locator("#toast")).to_contain_text(message)


def test_manager_navigation_to_main_modules(page):
    sign_in(page, "manager")

    expect(page.locator("#user-name")).to_contain_text("Morgan")
    expect(page.locator(".metric")).to_have_count(4)
    expect(page.locator("[data-page='admin']")).to_be_hidden()

    expected_headings = {
        "Work orders": "Work order register",
        "Inspections": "Inspection records",
        "Assets": "Asset register",
        "Customers & sites": "Customer directory",
        "Reports": "Operational reports",
    }
    for navigation_label, content_heading in expected_headings.items():
        open_page(page, navigation_label)
        expect(
            page.get_by_role("heading", name=content_heading, exact=True)
        ).to_be_visible()

    expect(page.get_by_role("heading", name="Work orders by status")).to_be_visible()
    expect(page.get_by_role("heading", name="Inspection outcomes")).to_be_visible()


def test_failed_inspection_creates_corrective_order_and_updates_asset(page):
    sign_in(page, "inspector")
    open_page(page, "Inspections")
    page.get_by_role("button", name="Record inspection").click()

    notes = f"E2E inspection found a damaged safety guard {uuid4().hex[:8]}."
    page.locator("#insp-form select[name='asset_id']").select_option(
        label="NS-PMP-014 · Transfer Pump 14"
    )
    page.locator("#insp-form select[name='result']").select_option("Failed")
    page.locator("#insp-form textarea[name='notes']").fill(notes)
    page.get_by_role("button", name="Submit inspection").click()

    expect_toast(page, "Corrective work order #")
    work_order_match = re.search(r"#(\d+)", page.locator("#toast").inner_text())
    assert work_order_match is not None
    corrective_work_order_id = work_order_match.group(1)
    inspection_row = page.locator("tbody tr").filter(has_text="NS-PMP-014").first
    expect(inspection_row).to_contain_text("Failed")
    expect(inspection_row).to_contain_text(f"WO #{corrective_work_order_id}")
    expect(inspection_row).to_contain_text("Riley Patel")

    open_page(page, "Work orders")
    page.locator("#search-order").fill("Corrective action: Transfer Pump 14")
    corrective_order = page.locator("#order-body tr").filter(
        has_text=f"#{corrective_work_order_id} · Corrective action"
    )
    expect(corrective_order).to_have_count(1)
    expect(corrective_order).to_contain_text("Inspection")
    expect(corrective_order).to_contain_text("High")
    expect(corrective_order).to_contain_text("Open")

    open_page(page, "Assets")
    page.locator("#asset-search").fill("NS-PMP-014")
    asset_row = page.locator("#asset-body tr").filter(has_text="NS-PMP-014")
    expect(asset_row).to_have_count(1)
    expect(asset_row).to_contain_text("Needs Service")


def test_manager_assigns_work_that_technician_completes(page):
    order_title = f"E2E assigned repair {uuid4().hex[:8]}"
    sign_in(page, "manager")
    open_page(page, "Work orders")
    page.get_by_role("button", name="New work order").click()

    enter_text(page.locator("#order-form input[name='title']"), order_title)
    enter_text(
        page.locator("#order-form textarea[name='description']"),
        "Repair the test asset and confirm it is safe to return to service.",
    )
    page.locator("#order-form select[name='site_id']").select_option(
        label="Northstar - Plant 1"
    )
    page.locator("#order-form select[name='asset_id']").select_option(
        label="NS-PMP-014 · Transfer Pump 14"
    )
    page.locator("#order-form select[name='priority']").select_option("High")
    technician_options = page.locator("#order-form select[name='assigned_to'] option")
    expect(technician_options).to_have_count(2)
    expect(technician_options.nth(1)).to_have_text("Taylor Chen")
    page.locator("#order-form select[name='assigned_to']").select_option(
        label="Taylor Chen"
    )
    page.get_by_role("button", name="Create work order").click()
    expect_toast(page, "Work order created")

    page.locator("#logout").click()
    expect(page.locator("#login-screen")).to_be_visible()
    sign_in(page, "tech")
    open_page(page, "Work orders")

    expect(page.get_by_role("heading", name="My assigned work")).to_be_visible()
    expect(page.locator("#new-order")).to_have_count(0)
    page.locator("#search-order").fill(order_title)
    work_order = page.locator("#order-body tr").filter(has_text=order_title)
    expect(work_order).to_have_count(1)
    expect(work_order).to_contain_text("Taylor Chen")
    expect(work_order).to_contain_text("High")
    expect(work_order).to_contain_text("Open")

    work_order.get_by_role("button", name="Update").click()
    page.locator("#new-status").select_option("In Progress")
    page.get_by_role("button", name="Save status").click()

    work_order = page.locator("#order-body tr").filter(has_text=order_title)
    expect(work_order).to_contain_text("In Progress")
    work_order.get_by_role("button", name="Update").click()
    page.locator("#new-status").select_option("Completed")
    page.get_by_role("button", name="Save status").click()

    work_order = page.locator("#order-body tr").filter(has_text=order_title)
    expect(work_order).to_contain_text("Completed")


def test_invalid_login_shows_error_then_allows_retry(page):
    page.goto(BASE)
    page.get_by_label("Username").fill("manager")
    page.get_by_label("Password").fill("incorrect-password")
    page.get_by_role("button", name="Sign in").click()

    error = page.get_by_text("Invalid username or password", exact=True)
    expect(error).to_be_visible()
    expect(page.locator("#login-screen")).to_be_visible()
    expect(page.locator("#app")).to_be_hidden()

    page.get_by_label("Password").fill("FieldFlow123!")
    page.get_by_role("button", name="Sign in").click()
    expect(page.locator("#app")).to_be_visible()
    expect(page.locator("#page-title")).to_have_text("Dashboard")
    expect(page.locator("#user-role")).to_have_text(re.compile("^manager$", re.I))


def test_user_can_sign_out_and_sign_in_as_another_role(page):
    sign_in(page, "manager")
    page.locator("#logout").click()

    expect(page.locator("#login-screen")).to_be_visible()
    expect(page.locator("#app")).to_be_hidden()
    expect(page.locator("#login-error")).to_be_empty()

    sign_in(page, "admin")
    expect(page.locator("#user-role")).to_have_text(re.compile("^admin$", re.I))
    expect(page.locator("[data-page='admin']")).to_be_visible()
    expect(page.locator("[data-page='reports']")).to_be_visible()


def test_manager_creates_searches_filters_and_updates_work_order(page):
    order_title = f"E2E filterable repair {uuid4().hex[:8]}"
    sign_in(page, "manager")
    open_page(page, "Work orders")
    page.get_by_role("button", name="New work order").click()

    page.locator("#order-form input[name='title']").fill(order_title)
    page.locator("#order-form textarea[name='description']").fill(
        "Inspect the lift and replace the worn component if required."
    )
    page.locator("#order-form select[name='site_id']").select_option(
        label="Cedar Ridge - Tower A"
    )
    page.locator("#order-form select[name='asset_id']").select_option(
        label="CR-LFT-002 · Passenger Lift 2"
    )
    page.locator("#order-form select[name='priority']").select_option("Critical")
    page.locator("#order-form select[name='assigned_to']").select_option("")
    page.locator("#order-form input[name='due_date']").fill("2027-01-15")
    page.get_by_role("button", name="Create work order").click()
    expect_toast(page, "Work order created")

    page.locator("#search-order").fill(order_title)
    order_row = page.locator("#order-body tr").filter(has_text=order_title)
    expect(order_row).to_have_count(1)
    expect(order_row).to_contain_text("Cedar Ridge - Tower A")
    expect(order_row).to_contain_text("CR-LFT-002")
    expect(order_row).to_contain_text("Unassigned")
    expect(order_row).to_contain_text("Critical")
    expect(order_row).to_contain_text("Open")
    expect(order_row).to_contain_text("2027-01-15")

    page.locator("#filter-status").select_option("Completed")
    expect(page.locator("#order-body tr")).to_have_text("No matching work orders.")
    page.locator("#filter-status").select_option("Open")
    order_row = page.locator("#order-body tr").filter(has_text=order_title)
    expect(order_row).to_be_visible()

    order_row.get_by_role("button", name="Update").click()
    page.locator("#new-status").select_option("On Hold")
    page.get_by_role("button", name="Save status").click()
    expect_toast(page, "Status updated")

    page.locator("#search-order").fill(order_title)
    order_row = page.locator("#order-body tr").filter(has_text=order_title)
    expect(order_row).to_contain_text("On Hold")
    page.locator("#filter-status").select_option("On Hold")
    expect(order_row).to_be_visible()


def test_passed_inspection_is_saved_without_corrective_order(page):
    sign_in(page, "inspector")
    open_page(page, "Inspections")
    page.get_by_role("button", name="Record inspection").click()

    notes = f"E2E routine check passed {uuid4().hex[:8]}."
    page.locator("#insp-form select[name='asset_id']").select_option(
        label="CR-LFT-002 · Passenger Lift 2"
    )
    page.locator("#insp-form select[name='result']").select_option("Passed")
    page.locator("#insp-form textarea[name='notes']").fill(notes)
    page.get_by_role("button", name="Submit inspection").click()

    expect_toast(page, "Inspection saved")
    inspection_row = page.locator("tbody tr").filter(has_text="CR-LFT-002").first
    expect(inspection_row).to_contain_text("Passed")
    expect(inspection_row).to_contain_text("Riley Patel")
    expect(inspection_row).not_to_contain_text("WO #")


def test_asset_search_filters_results_and_handles_no_matches(page):
    sign_in(page, "manager")
    open_page(page, "Assets")

    asset_rows = page.locator("#asset-body tr")
    expect(asset_rows).to_have_count(4)

    search = page.locator("#asset-search")
    search.fill("CR-LFT-002")
    expect(asset_rows).to_have_count(1)
    expect(asset_rows).to_contain_text("Passenger Lift 2")
    expect(asset_rows).to_contain_text("Cedar Ridge Properties")

    search.fill("no-such-asset")
    expect(asset_rows).to_have_count(1)
    expect(asset_rows).to_have_text("No assets found.")

    search.fill("")
    expect(asset_rows).to_have_count(4)


def test_customer_directory_shows_accounts_and_their_sites(page):
    sign_in(page, "manager")
    open_page(page, "Customers & sites")

    expect(page.get_by_role("heading", name="Customer directory")).to_be_visible()
    directory = page.locator("#content")
    for customer in [
        "Northstar Foods",
        "Cedar Ridge Properties",
        "Westline Logistics",
    ]:
        expect(directory.get_by_text(customer, exact=True)).to_be_visible()

    for site in [
        "Northstar - Plant 1",
        "Cedar Ridge - Tower A",
        "Westline - Distribution Hub",
    ]:
        expect(directory.get_by_text(site, exact=False)).to_be_visible()

    expect(directory.get_by_text("100 Mill Road, Guelph, ON")).to_be_visible()
    expect(directory.get_by_text("22 King Street, Toronto, ON")).to_be_visible()
    expect(directory.get_by_text("8 Rail Avenue, Kitchener, ON")).to_be_visible()


def test_administrator_can_review_user_directory(page):
    sign_in(page, "admin")
    open_page(page, "Administration")

    expect(page.get_by_role("heading", name="User administration")).to_be_visible()
    user_rows = page.locator("tbody tr")
    expect(user_rows).to_have_count(4)

    for username, role in [
        ("admin", "admin"),
        ("manager", "manager"),
        ("tech", "technician"),
        ("inspector", "inspector"),
    ]:
        user_row = user_rows.filter(has_text=username)
        expect(user_row).to_be_visible()
        expect(user_row).to_contain_text(role)
        expect(user_row).to_contain_text("Active")

    expect(page.get_by_text("Role model")).to_be_visible()
    expect(page.get_by_text("Technician", exact=True)).to_be_visible()


def test_inspector_can_record_follow_up_but_cannot_create_work_orders(page):
    sign_in(page, "inspector")
    expect(page.locator("[data-page='reports']")).to_be_hidden()
    expect(page.locator("[data-page='admin']")).to_be_hidden()

    open_page(page, "Work orders")
    expect(page.locator("#new-order")).to_have_count(0)

    open_page(page, "Inspections")
    page.get_by_role("button", name="Record inspection").click()
    page.locator("#insp-form select[name='asset_id']").select_option(
        label="WL-DOOR-008 · Loading Door 8"
    )
    page.locator("#insp-form select[name='result']").select_option("Needs Follow-up")
    page.locator("#insp-form textarea[name='notes']").fill(
        "E2E check requires a follow-up visit."
    )
    page.get_by_role("button", name="Submit inspection").click()

    expect_toast(page, "Inspection saved")
    inspection_row = page.locator("tbody tr").filter(has_text="WL-DOOR-008").first
    expect(inspection_row).to_contain_text("Needs Follow-up")
    expect(inspection_row).not_to_contain_text("WO #")


# YOUR TEST: add your own end-to-end user journey here to complete the 12-test suite.
