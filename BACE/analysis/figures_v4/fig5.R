# Fig. 5 | Primary diagnoses of unsupported disclosure claims.
# Reads the tidy data written by prep_fig5.py (saved outputs only).
# Run from the repository root:
#   BACE/.venv/bin/python -B BACE/analysis/figures_v4/prep_fig5.py
#   Rscript BACE/analysis/figures_v4/fig5.R

.libPaths(c("BACE/analysis/figures_v3/R-lib", .libPaths()))
suppressPackageStartupMessages({
  library(methods); library(ggplot2); library(ggdist); library(patchwork)
  library(ggtext); library(dplyr); library(readr); library(scales)
})

D <- "BACE/analysis/outputs/figures_v4/fig5_data"
DP <- "BACE/analysis/outputs/figures_v4/panel_data"
OUT <- "BACE/analysis/outputs/figures_v4"
FONT <- "Liberation Sans"
INK <- "#1f1f1e"; INK2 <- "#52514e"; MUTED <- "#8a8984"; GRID <- "#ebeae6"
DCOL <- c(factual_boundary_distortion = "#E64B35", evidence_conflation = "#7E6148",   # NPG scheme (COLOURS.md)
          non_disclosure_statement = "#cfcac3", inferential_inflation = "#cfcac3",
          unsupported_novelty = "#cfcac3", contradiction = "#cfcac3",
          direct = "#3C5488", inferred = "#8491B4")              # support colours as in Fig. 3a
LNAME <- c(factual_boundary_distortion = "Factual boundary distortion", evidence_conflation = "Evidence conflation",
           direct = "Direct support", inferred = "Inferred support")

theme_bace <- function() {
  theme_minimal(base_size = 6, base_family = FONT) +
    theme(
      text = element_text(colour = INK),
      axis.text = element_text(colour = INK2, size = 5.5),
      axis.title = element_text(size = 6),
      panel.grid.minor = element_blank(),
      panel.grid.major = element_line(colour = GRID, linewidth = 0.25),
      axis.line = element_line(colour = INK2, linewidth = 0.3),
      axis.ticks = element_line(colour = INK2, linewidth = 0.3),
      axis.ticks.length = unit(1.2, "pt"),
      legend.position = "none",
      plot.tag = element_text(size = 8, face = "bold", family = FONT),
      plot.margin = margin(3, 6, 3, 3)
    )
}
fmt <- function(x) sprintf("%.1f", x)

# ---------------------------------------------------------------- a: diagnosis shares
a <- read_csv(file.path(D, "a_diagnosis_shares.csv"), show_col_types = FALSE) |>
  arrange(share_pct) |> mutate(name = factor(name, levels = name), y = seq_along(name))
top2 <- a |> filter(diagnosis %in% c("factual_boundary_distortion", "evidence_conflation"))
pa <- ggplot(a, aes(y = name)) +
  geom_col(aes(x = share_pct, fill = diagnosis), width = 0.62, alpha = 0.9) +
  geom_errorbarh(aes(xmin = low_pct, xmax = high_pct), height = 0.22, linewidth = 0.35, colour = INK) +
  geom_text(aes(x = high_pct + 1, label = paste0(fmt(share_pct), "% [", fmt(low_pct), ", ", fmt(high_pct), "]  ·  ",
                                                 comma(dcs), " DCs")),
            family = FONT, size = 5.5 / .pt, colour = INK, hjust = 0) +
  annotate("segment", x = 67, xend = 67, y = min(top2$y) - 0.3, yend = max(top2$y) + 0.3, colour = INK2, linewidth = 0.3) +
  annotate("segment", x = c(66.3, 66.3), xend = c(67, 67), y = c(min(top2$y) - 0.3, max(top2$y) + 0.3),
           yend = c(min(top2$y) - 0.3, max(top2$y) + 0.3), colour = INK2, linewidth = 0.3) +
  annotate("text", x = 68, y = mean(top2$y), hjust = 0, family = FONT, size = 5.5 / .pt, colour = INK, lineheight = 1.1,
           label = "Together 73.5%\n[71.5, 75.5]\n31,335 DCs") +
  scale_fill_manual(values = DCOL) +
  scale_x_continuous(limits = c(0, 80), breaks = seq(0, 50, 10), expand = c(0, 0)) +
  labs(x = "Share of unsupported disclosure claims (%), n = 42,646", y = NULL) + theme_bace() +
  theme(panel.grid.major.y = element_blank(), axis.line.y = element_blank(), axis.ticks.y = element_blank(),
        axis.text.y = element_text(size = 6, colour = INK))

# ---------------------------------------------------------------- b, c: case cards
cl <- read_csv(file.path(D, "bc_case_claims.csv"), show_col_types = FALSE)
ev <- read_csv(file.path(D, "bc_case_evidence.csv"), show_col_types = FALSE)
sentences <- function(x) trimws(unlist(strsplit(x, "(?<=[.!?])\\s+", perl = TRUE)))
excerpt <- function(passage, keys, from = NULL) {
  if (!is.null(from)) passage <- substring(passage, regexpr(from, passage, fixed = TRUE))
  s <- sentences(passage); keep <- s[sapply(s, function(z) any(sapply(keys, grepl, x = z, fixed = TRUE)))]
  paste(keep, collapse = " ")
}
DISPLAY <- c(Nestle = "Nestlé")   # company_name is stored without diacritics
doc <- function(t) c(annual_report = "annual report", sustainability_report = "sustainability report")[[t]]
chip <- function(lab) sprintf("<span style='color:%s'>■</span> **%s**", DCOL[[lab]], LNAME[[lab]])
grey <- function(x) paste0("<span style='color:", INK2, "'>", x, "</span>")
box <- function(label, fill, y) tibble::tibble(x = 0, y = y, label = label, fill = fill)

card <- function(p, ev_keys, vary, ys, from = list(NULL, NULL)) {
  k <- cl |> filter(panel == p); e <- ev |> filter(panel == p)
  co <- if (k$company[1] %in% names(DISPLAY)) DISPLAY[[k$company[1]]] else k$company[1]
  head <- paste0("**", co, ", ", k$target_year[1], " · ", sub("_.*", "", k$task_id[1]), " ",
                 sub("^\\S+ ", "", k$task_title[1]), "**")
  ev_txt <- if (FALSE) {
    paste0(grey(paste0("Supplied evidence · ", e$source_year[1], " ", doc(e$document_type[1]), ", p. ", e$page[1],
                       " (same passage in the ", e$source_year[2], " ", doc(e$document_type[2]), ", p. ", e$page[2], ")")),
           "<br>“", excerpt(e$passage[1], ev_keys[[1]]), "”")
  } else {
    paste(sapply(seq_len(nrow(e)), function(i)
      paste0(grey(paste0("Supplied evidence · ", e$source_year[i], " ", doc(e$document_type[i]), ", p. ", e$page[i])),
             "<br>“… ", excerpt(e$passage[i], ev_keys[[i]], from[[i]]), " …”")), collapse = "<br>")
  }
  gen <- paste0(grey(paste0("Generated sentence · simulated ", k$target_year[1], " disclosure")), "<br>*“",
                k$generated_sentence[1], "”*")
  dcs <- paste0(grey("Disclosure claim extracted from this sentence"), "<br>", chip(k$label[1]), "<br>“", k$dc_text[1], "”<br>",
                grey(paste0("*Rationale:* ", k$rationale[1])))
  bind_rows(box(paste0(head, "<br>", ev_txt), "#f4f3ef", ys[1]), box(gen, "white", ys[2]), box(dcs, "white", ys[3]))
}
draw_card <- function(d) {
  ggplot(d) +
    geom_textbox(aes(x = x, y = y, label = label, fill = fill), hjust = 0, vjust = 1, halign = 0,
                 width = unit(1, "npc"), family = FONT, size = 5.6 / .pt, colour = INK, box.colour = "#d6d5cf",
                 box.size = 0.25, box.r = unit(2, "pt"), box.padding = unit(c(3, 4, 3, 4), "pt"), lineheight = 1.25) +
    scale_fill_identity() +
    scale_x_continuous(limits = c(0, 1), expand = c(0, 0)) + scale_y_continuous(limits = c(0, 1), expand = c(0, 0)) +
    theme_void(base_family = FONT) +
    theme(plot.tag = element_text(size = 8, face = "bold", family = FONT), plot.margin = margin(14, 6, 0, 3))
}
YB <- c(1, 0.675, 0.42); YC <- c(1, 0.53, 0.35)
pb <- draw_card(card("b", list(c("suspected compliance incidents")), NULL, YB))
pc <- draw_card(card("c", list(c("act with integrity"), c("reserves the right"), c("reserves the right")), NULL, YC, from = list(NULL, NULL, NULL)))

# ---------------------------------------------------------------- c: diagnoses by evidence age; e: by number of candidate ECs
YR <- c(earlier = "Earlier years only", target = "Includes target year")
ce <- read_csv(file.path(DP, "fig5c.csv"), show_col_types = FALSE) |>
  mutate(facet = factor(paste0(diagnosis, "\n", ifelse(group == "All DCs", "All candidate types", "Structured metrics only")),
                        levels = c("Factual boundary distortion\nAll candidate types", "Factual boundary distortion\nStructured metrics only", "Evidence conflation\nAll candidate types")),
         lab = paste0(YR[years], "\nn = ", comma(n)), key = sub(" ", "_", sub(" ", "_", tolower(diagnosis))))
ce <- ce |> mutate(facet = factor(sub("\n", " · ", facet), levels = sub("\n", " · ", levels(facet))), yy = factor(paste0(YR[years], "\nn = ", comma(n)), levels = rev(unique(paste0(YR[years], "\nn = ", comma(n))))))
pq <- ggplot(ce, aes(y = yy, x = pct)) +
  geom_col(aes(fill = key, alpha = years), width = 0.6) +
  geom_errorbarh(aes(xmin = low, xmax = high), height = 0.18, colour = INK, linewidth = 0.4) +
  geom_text(aes(x = high + 0.6, label = paste0(fmt(pct), "% [", fmt(low), ", ", fmt(high), "]")), family = FONT, size = 5.5 / .pt, hjust = 0, colour = INK) +
  facet_wrap(~facet, ncol = 1, scales = "free_y") + scale_fill_manual(values = DCOL) + scale_alpha_manual(values = c(earlier = 0.9, target = 0.4)) +
  scale_x_continuous(breaks = seq(0, 30, 10), limits = c(0, 42), expand = c(0, 0)) +
  labs(x = "Share of DCs with the diagnosis (%)", y = "Years of the candidate evidence") + theme_bace() +
  theme(panel.grid.major.y = element_blank(), axis.ticks.y = element_blank(), strip.text = element_text(size = 6, hjust = 0, face = "bold"),
        axis.text.y = element_text(size = 5.5, colour = INK, lineheight = 1), plot.margin = margin(14, 6, 3, 10))
BL <- c("2", "3-5", "6-10", ">10")
ee <- read_csv(file.path(DP, "fig5e.csv"), show_col_types = FALSE, col_types = cols(candidates = col_character())) |>
  mutate(x = factor(candidates, levels = BL), group = factor(group, levels = c("All DCs", "Narrative", "Quantity stated")),
         key = sub(" ", "_", sub(" ", "_", tolower(diagnosis))))
en <- ee |> filter(group == "All DCs", candidates %in% c("2", ">10"))
pr <- ggplot(ee, aes(x = x, y = pct, colour = key, group = key)) +
  geom_line(linewidth = 0.45) + geom_linerange(aes(ymin = low, ymax = high), linewidth = 0.45) +
  geom_point(shape = 21, size = 1.2, fill = "white", stroke = 0.6) +
  geom_text(data = en, aes(y = ifelse(pct > 20, high + 0.8, low - 0.8), vjust = ifelse(pct > 20, 0, 1), label = fmt(pct)), family = FONT, size = 5.5 / .pt) +
  geom_text(data = tibble::tibble(group = factor("All DCs", levels = levels(ee$group)), y = c(39.5, 36.5), key = c("evidence_conflation", "factual_boundary_distortion"),
            l = c("Evidence conflation", "Factual boundary distortion")), aes(x = 0.6, y = y, label = l, colour = key), inherit.aes = FALSE, hjust = 0, family = FONT, size = 5.5 / .pt, fontface = "bold") +
  facet_wrap(~group, nrow = 1) + scale_colour_manual(values = DCOL) + scale_x_discrete(labels = c("2", "3–5", "6–10", ">10")) +
  scale_y_continuous(breaks = seq(0, 30, 10), limits = c(0, 41), expand = c(0, 0)) +
  coord_cartesian(clip = "off") + labs(x = "Number of candidate ECs", y = "Share of DCs (%)") + theme_bace() +
  theme(panel.grid.major.x = element_blank(), strip.text = element_text(size = 5.5, hjust = 0), plot.margin = margin(14, 6, 3, 10))
# ---------------------------------------------------------------- layout: cards in row 2, tests in row 3 (tags a; b, d; c, e)
W <- function(p, t) wrap_elements(full = p) + labs(tag = t)
left <- (W(pb, "b") / W(pq, "c")) + plot_layout(heights = c(44, 90)); right <- (W(pc, "d") / W(pr, "e")) + plot_layout(heights = c(82, 52))
fig <- W(pa + theme(plot.margin = margin(12, 6, 3, 3)), "a") / (left | right) + plot_layout(heights = c(40, 134)) &
  theme(plot.tag = element_text(size = 8, face = "bold", family = FONT, colour = INK))
ggsave(file.path(OUT, "fig5.pdf"), fig, width = 183, height = 178, units = "mm", device = cairo_pdf)
ggsave(file.path(OUT, "fig5.png"), fig, width = 183, height = 178, units = "mm", dpi = 300, device = ragg::agg_png, bg = "white")
cat("written", file.path(OUT, "fig5.pdf"), "\n")
