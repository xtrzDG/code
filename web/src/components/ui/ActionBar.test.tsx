import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ActionBar } from "./ActionBar";

describe("the shared action bar", () => {
  it("keeps the live status before the one submit action in both directions", () => {
    const submit = vi.fn();
    const form = (dir: "rtl" | "ltr") => (
      <form dir={dir} onSubmit={(event) => { event.preventDefault(); submit(); }}>
        <ActionBar inForm result={<span role="status">Saved</span>}>
          <button type="submit">Publish</button>
        </ActionBar>
      </form>
    );
    const view = render(form("ltr"));
    for (const direction of ["ltr", "rtl"] as const) {
      view.rerender(form(direction));
      const button = screen.getByRole("button", { name: "Publish" });
      const status = screen.getByRole("status");
      expect(status.closest("[data-modal-footer]")).toBe(button.closest("[data-action-bar]"));
      expect(status.compareDocumentPosition(button) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
      fireEvent.click(button);
    }
    expect(submit).toHaveBeenCalledTimes(2);
  });

  it("can replace a busy message with an error without remounting the focused action", () => {
    const view = (failed: boolean) => (
      <ActionBar result={failed ? <p role="alert">Retry</p> : <p role="status">Saving</p>}>
        <button type="button">Save</button>
      </ActionBar>
    );
    const { rerender } = render(view(false));
    const button = screen.getByRole("button");
    button.focus();
    rerender(view(true));
    expect(screen.getByRole("alert").textContent).toBe("Retry");
    expect(document.activeElement).toBe(button);
    expect(screen.queryByRole("status")).toBeNull();
  });
});
