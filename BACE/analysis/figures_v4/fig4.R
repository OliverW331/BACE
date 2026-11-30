# Fig. 4 | Evidence participation: ECCR, source age and disclosure support.
# Reads the tidy data written by prep_fig4.py (saved outputs only). Run from the repository root:
#   BACE/.venv/bin/python -B BACE/analysis/figures_v3/prep_fig4.py
#   Rscript BACE/analysis/figures_v4/fig4.R

.libPaths(c("BACE/analysis/figures_v3/R-lib", .libPaths()))
suppressPackageStartupMessages({
  library(methods); library(ggplot2); library(ggdist); library(patchwork); library(dplyr); library(readr); library(scales)
})
D <- "BACE/analysis/outputs/figures_v3/fig4_data"
DP <- "BACE/analysis/outputs/figures_v4/panel_data"
OUT <- "BACE/analysis/outputs/figures_v4"
FONT <- "Liberation Sans"
BLUE <- "#3C5488"                                        # BACE support, as in Figs 2 and 3
EV <- "#00A087"                                          # evidence / ECCR, as in the former Fig. 3d
INK <- "#1f1f1e"; INK2 <- "#52514e"; GRID <- "#ebeae6"
TYPE <- c("All ECs" = INK, "Structured metric" = "#006b5a", "PDF narrative passage" = EV, "PDF table row" = "#91D1C2")

theme_bace <- function() {
  theme_minimal(base_size = 6, base_family = FONT) +
    theme(text = element_text(colour = INK), axis.text = element_text(colour = INK2, size = 5.5),
          axis.title = element_text(size = 6), panel.grid.minor = element_blank(),
          panel.grid.major = element_line(colour = GRID, linewidth = 0.25),
          axis.line = element_line(colour = INK2, linewidth = 0.3), axis.ticks = element_line(colour = INK2, linewidth = 0.3),
          axis.ticks.length = unit(1.2, "pt"), legend.position = "none", legend.text = element_text(size = 5.5),
          legend.key.size = unit(6, "pt"), plot.tag = element_text(size = 8, face = "bold", family = FONT),
          plot.margin = margin(3, 6, 3, 3))
}
no_y <- theme(panel.grid.major.y = element_blank(), axis.line.y = element_blank(),
              axis.ticks.y = element_blank(), axis.text.y = element_blank())
fmt <- function(x) sprintf("%.1f", x)
txt <- function(...) annotate("text", family = FONT, size = 5.5 / .pt, colour = INK, ...)

# ---------------------------------------------------------------- a: ECCR raincloud (formerly Fig. 3d)
bd <- read_csv(file.path(D, "a_eccr.csv"), show_col_types = FALSE)
s <- read_csv(file.path(D, "a_eccr_summary.csv"), show_col_types = FALSE)
pa <- ggplot(bd, aes(x = eccr_pct, y = "all")) +
  stat_slab(adjust = 0.7, height = 0.95, alpha = 0.35, fill = EV, colour = NA, position = position_nudge(y = 0.04)) +
  stat_dots(side = "bottom", quantiles = 150, height = 0.62, dotsize = 1.05, fill = EV, colour = EV,
            position = position_nudge(y = -0.04)) +
  stat_pointinterval(.width = c(0.5, 0.95), point_interval = "median_qi", point_size = 1,
                     interval_size_range = c(0.4, 1.1), colour = INK, position = position_nudge(y = -0.02)) +
  annotate("point", x = s$mean_pct, y = 1.2, shape = 23, size = 1.7, fill = "white", colour = INK, stroke = 0.45) +
  txt(x = 50, y = 0.3, vjust = 1,
      label = paste0("median ", fmt(s$median_pct), "%  ·  IQR ", fmt(s$q25_pct), "–", fmt(s$q75_pct), "%")) +
  txt(x = s$mean_pct + 2.5, y = 1.2, hjust = 0,
      label = paste0("mean ", fmt(s$mean_pct), "% [", fmt(s$low_pct), ", ", fmt(s$high_pct), "]")) +
  scale_x_continuous(breaks = seq(0, 100, 20), expand = c(0, 0)) +
  coord_cartesian(xlim = c(0, 101), ylim = c(0.1, 2.0), expand = FALSE) +
  labs(x = "Evidence Claim Coverage Rate, ECCR (%)", y = NULL) + theme_bace() + no_y

# ---------------------------------------------------------------- b: participation by source age and card type
age <- read_csv(file.path(D, "b_participation_by_age.csv"), show_col_types = FALSE) |>
  filter(type %in% names(TYPE)) |>
  mutate(type = factor(type, levels = names(TYPE)),
         agel = factor(ifelse(source_age == 0, "t", paste0("t−", source_age)), levels = c("t", paste0("t−", 1:4))))
dodge <- position_dodge(width = 0.45)
pb <- ggplot(age, aes(x = agel, y = participation_pct, colour = type, group = type)) +
  geom_line(position = dodge, linewidth = 0.4) +
  geom_linerange(aes(ymin = low_pct, ymax = high_pct), position = dodge, linewidth = 0.45) +
  geom_point(aes(size = type == "All ECs"), position = dodge, shape = 21, fill = "white", stroke = 0.6) +
  scale_size_manual(values = c(`TRUE` = 1.5, `FALSE` = 1.1), guide = "none") +
  scale_colour_manual(values = TYPE, name = NULL) +
  scale_y_continuous(limits = c(0, 82), breaks = seq(0, 80, 20), expand = c(0, 0)) +
  labs(x = "Source year relative to target year", y = "ECs in accepted support sets (%)") +
  theme_bace() + theme(panel.grid.major.x = element_blank(), legend.position = c(1, 1.02),
                       legend.justification = c(1, 1), legend.background = element_blank())

# ---------------------------------------------------------------- c: disclosure support by ECCR quartile
q <- read_csv(file.path(D, "c_support_by_eccr_quartile.csv"), show_col_types = FALSE) |>
  mutate(lab = sprintf("%s\n%.1f–%.1f%%", sub(" \\(.*\\)", "", eccr_quartile), eccr_min_pct, eccr_max_pct),
         lab = factor(lab, levels = lab))
rho <- read_csv(file.path(D, "c_rank_correlation.csv"), show_col_types = FALSE)
pc <- ggplot(q, aes(x = lab, y = mean_support_pct)) +
  geom_col(width = 0.62, fill = BLUE, alpha = 0.35) +
  geom_linerange(aes(ymin = low_pct, ymax = high_pct), colour = INK, linewidth = 0.45) +
  geom_point(colour = INK, size = 1) +
  geom_text(aes(y = high_pct + 1.5, label = fmt(mean_support_pct)), family = FONT, size = 5.5 / .pt,
            colour = INK, vjust = 0) +
  txt(x = 0.55, y = 78, hjust = 0, colour = INK2,
      label = sprintf("Spearman ρ = %.2f [%.2f, %.2f]", rho$estimate, rho$low, rho$high)) +
  scale_y_continuous(limits = c(0, 82), breaks = seq(0, 80, 20), expand = c(0, 0)) +
  labs(x = "ECCR quartile of disclosures (range)", y = "Mean DCSR (%)") +
  theme_bace() + theme(panel.grid.major.x = element_blank())

dq <- read_csv(file.path(DP, "fig4d.csv"), show_col_types = FALSE) |> mutate(opp = quadrant %in% c("highD_lowE", "lowD_highE"))
me <- median(dq$eccr_pct); md <- median(dq$dcsr_pct); N <- table(dq$quadrant)
pd_ <- ggplot(dq, aes(eccr_pct, dcsr_pct)) +
  geom_point(data = ~ filter(.x, !opp), size = 0.5, stroke = 0, alpha = 0.35, colour = "#a9a7a0") +
  geom_point(data = ~ filter(.x, opp), size = 0.6, stroke = 0, alpha = 0.6, colour = BLUE) +
  geom_vline(xintercept = me, colour = INK2, linewidth = 0.3, linetype = "22") + geom_hline(yintercept = md, colour = INK2, linewidth = 0.3, linetype = "22") +
  txt(x = 1, y = 108, hjust = 0, vjust = 0.5, label = sprintf("High DCSR, low ECCR: %d", N[["highD_lowE"]]), fontface = "bold") +
  txt(x = 100, y = 108, hjust = 1, vjust = 0.5, label = sprintf("Both high: %d", N[["highD_highE"]])) +
  txt(x = 1, y = -6, hjust = 0, label = sprintf("Both low: %d", N[["lowD_lowE"]])) +
  txt(x = 100, y = -6, hjust = 1, label = sprintf("Low DCSR, high ECCR: %d", N[["lowD_highE"]]), fontface = "bold") +
  scale_x_continuous(breaks = seq(0, 100, 20)) + scale_y_continuous(breaks = seq(0, 100, 20)) +
  coord_cartesian(xlim = c(0, 101), ylim = c(-10, 112), expand = FALSE) +
  labs(x = "ECCR (%)", y = "DCSR (%)") + theme_bace()
fig <- ((pa | pb) + plot_layout(widths = c(0.9, 1.1))) / ((pc | pd_) + plot_layout(widths = c(0.9, 1.1))) + plot_annotation(tag_levels = "a") &
  theme(plot.tag = element_text(size = 8, face = "bold", family = FONT))
ggsave(file.path(OUT, "fig4.pdf"), fig, width = 183, height = 120, units = "mm", device = cairo_pdf)
ggsave(file.path(OUT, "fig4.png"), fig, width = 183, height = 120, units = "mm", dpi = 300, device = ragg::agg_png, bg = "white")
cat("written fig4\n")
