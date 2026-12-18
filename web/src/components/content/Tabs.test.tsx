import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { Tabs } from "./Tabs";

const tabs = ["first", "middle", "last"].map((key) => ({ key, label: key }));

describe.each(["ltr", "rtl"])("keyboard tabs in %s", (direction) => {
  it("moves visually, wraps, and keeps Home/End in reading order", () => {
    const select = vi.fn();
    render(<Tabs label="Sort" selected="first" tabs={tabs} onSelect={select}>First page</Tabs>);
    const [first, middle, last] = screen.getAllByRole("tab");
    for (const button of [first!, middle!, last!]) button.style.direction = direction;
    fireEvent.keyDown(first!, { key: "ArrowRight" });
    expect(document.activeElement).toBe(direction === "rtl" ? last : middle);
    expect(select).toHaveBeenCalledWith(direction === "rtl" ? "last" : "middle");
    fireEvent.keyDown(first!, { key: "ArrowLeft" });
    expect(document.activeElement).toBe(direction === "rtl" ? middle : last);
    fireEvent.keyDown(middle!, { key: "End" });
    expect(document.activeElement).toBe(last);
    fireEvent.keyDown(last!, { key: "Home" });
    expect(document.activeElement).toBe(first);
  });
});
