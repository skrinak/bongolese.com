import { Box, Link, List, ListItem, ListItemText, Typography } from "@mui/material";
import type { ReactNode } from "react";
import { AGREEMENT_TEXT } from "../legal/agreement";

function withLinks(text: string): ReactNode[] {
  return text.split(/(https?:\/\/\S+?)(?=[),.;:]*(?:\s|$))/u).map((part, i) =>
    /^https?:\/\//u.test(part) ? (
      <Link key={i} href={part} target="_blank" rel="noreferrer">
        {part}
      </Link>
    ) : (
      part
    ),
  );
}

type Block = { kind: "title" | "heading" | "paragraph"; text: string } | { kind: "list"; items: string[] };

function parse(markdown: string): Block[] {
  const blocks: Block[] = [];
  for (const chunk of markdown.split(/\n\s*\n/u)) {
    const lines = chunk.split("\n").map((l) => l.trim()).filter(Boolean);
    const first = lines[0];
    if (!first) continue;
    if (first.startsWith("# ")) blocks.push({ kind: "title", text: first.slice(2) });
    else if (first.startsWith("## ")) blocks.push({ kind: "heading", text: first.slice(3) });
    else if (/^\d+\. /u.test(first)) {
      const items: string[] = [];
      for (const line of lines) {
        if (/^\d+\. /u.test(line)) items.push(line.replace(/^\d+\. /u, ""));
        else items[items.length - 1] = `${items[items.length - 1] ?? ""} ${line}`;
      }
      blocks.push({ kind: "list", items });
    } else blocks.push({ kind: "paragraph", text: lines.join(" ") });
  }
  return blocks;
}

export function ContributorAgreement({ hideTitle = false }: { hideTitle?: boolean }) {
  return (
    <Box>
      {parse(AGREEMENT_TEXT).map((block, i) => {
        if (block.kind === "title")
          return hideTitle ? null : (
            <Typography key={i} variant="h3" component="h3" gutterBottom>
              {block.text}
            </Typography>
          );
        if (block.kind === "heading")
          return (
            <Typography key={i} variant="body1" sx={{ fontWeight: 650, mt: 2, mb: 0.5 }}>
              {block.text}
            </Typography>
          );
        if (block.kind === "list")
          return (
            <List key={i} dense disablePadding sx={{ listStyleType: "decimal", pl: 3 }}>
              {block.items.map((item, j) => (
                <ListItem key={j} sx={{ display: "list-item", py: 0.25 }}>
                  <ListItemText primary={withLinks(item)} />
                </ListItem>
              ))}
            </List>
          );
        return (
          <Typography key={i} variant="body2" sx={{ mb: 1 }}>
            {withLinks(block.text)}
          </Typography>
        );
      })}
    </Box>
  );
}
