library(sf)
library(dplyr)
library(readr)
library(ggplot2)
library(scales)
library(patchwork)

base_dir <- "/Users/kurtsemm/Documents/Lake Mead Powell CAT Graphic/Utah focus"
code_dir <- file.path(base_dir, "code")
data_dir <- file.path(base_dir, "data")
png_dir <- file.path(base_dir, "figures", "png")
pdf_dir <- file.path(base_dir, "figures", "pdf")
dir.create(code_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(data_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(png_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(pdf_dir, recursive = TRUE, showWarnings = FALSE)

elevation_path <- "/Users/kurtsemm/Downloads/49 (1).csv"
release_path <- "/Users/kurtsemm/Downloads/42 (1).csv"
alfalfa_state_path <- "/Users/kurtsemm/Library/CloudStorage/OneDrive-barnard.edu/Manuscripts/Ground Rent/alfalfa_production_over_time.csv"
alfalfa_county_path <- "/Users/kurtsemm/Downloads/0F6F8604-449B-3A76-A880-458CC5D0BEAD.csv"
county_shp_path <- file.path(data_dir, "utah_counties_2024", "tl_2024_us_county.shp")

timeseries_png <- file.path(png_dir, "lake_powell_utah_timeseries_2000_present.png")
timeseries_pdf <- file.path(pdf_dir, "lake_powell_utah_timeseries_2000_present.pdf")
map_png <- file.path(png_dir, "utah_alfalfa_county_exposure_2022.png")
map_pdf <- file.path(pdf_dir, "utah_alfalfa_county_exposure_2022.pdf")
monthly_csv <- file.path(data_dir, "lake_powell_monthly_elevation_2000_present.csv")
release_csv <- file.path(data_dir, "lake_powell_monthly_total_release_2000_present.csv")
annual_csv <- file.path(data_dir, "utah_alfalfa_production_tons_2000_present.csv")
county_csv <- file.path(data_dir, "utah_alfalfa_county_tons_2022.csv")

elevation <- read_csv(elevation_path, show_col_types = FALSE) %>%
  mutate(datetime = as.Date(datetime)) %>%
  group_by(datetime = as.Date(format(datetime, "%Y-%m-01"))) %>%
  summarise(elevation_ft = mean(`pool elevation`, na.rm = TRUE), .groups = "drop") %>%
  filter(datetime >= as.Date("2000-01-01"))

low_elev <- elevation %>% slice_min(elevation_ft, n = 1, with_ties = FALSE)
latest_elev <- elevation %>% slice_max(datetime, n = 1, with_ties = FALSE)

write_csv(elevation, monthly_csv)

release <- read_csv(release_path, show_col_types = FALSE) %>%
  mutate(datetime = as.Date(datetime)) %>%
  group_by(datetime = as.Date(format(datetime, "%Y-%m-01"))) %>%
  summarise(total_release_cfs = mean(`total release`, na.rm = TRUE), .groups = "drop") %>%
  filter(datetime >= as.Date("2000-01-01"))

latest_release <- release %>% slice_max(datetime, n = 1, with_ties = FALSE)

write_csv(release, release_csv)

alfalfa_state <- read_csv(alfalfa_state_path, show_col_types = FALSE) %>%
  filter(
    Program == "SURVEY",
    Period == "YEAR",
    Domain == "TOTAL",
    State == "UTAH",
    grepl("PRODUCTION, MEASURED IN TONS", `Data Item`)
  ) %>%
  transmute(
    Year = as.integer(Year),
    alfalfa_tons = parse_number(as.character(Value))
  ) %>%
  filter(Year >= 2000)

alfalfa_low <- alfalfa_state %>% slice_min(alfalfa_tons, n = 1, with_ties = FALSE)

write_csv(alfalfa_state, annual_csv)

alfalfa_county <- read_csv(alfalfa_county_path, show_col_types = FALSE) %>%
  filter(
    State == "UTAH",
    `Geo Level` == "COUNTY",
    Year == 2022,
    grepl("PRODUCTION, MEASURED IN TONS", `Data Item`)
  ) %>%
  transmute(
    COUNTYFP = sprintf("%03d", as.integer(`County ANSI`)),
    County = tools::toTitleCase(tolower(County)),
    alfalfa_tons_2022 = parse_number(as.character(Value))
  )

write_csv(alfalfa_county, county_csv)

utah_counties <- st_read(county_shp_path, quiet = TRUE) %>%
  filter(STATEFP == "49") %>%
  left_join(alfalfa_county, by = "COUNTYFP")

top_counties <- alfalfa_county %>%
  arrange(desc(alfalfa_tons_2022)) %>%
  slice_head(n = 5) %>%
  mutate(label = paste0(County, ": ", comma(alfalfa_tons_2022)))

top_county_text <- paste(top_counties$label, collapse = "\n")

p1 <- ggplot(elevation, aes(x = datetime, y = elevation_ft)) +
  geom_line(color = "#8c510a", linewidth = 2.4, lineend = "round") +
  geom_hline(yintercept = 3490, color = "#b2182b", linetype = "dashed", linewidth = 1.2) +
  geom_hline(yintercept = 3525, color = "#d6604d", linetype = "dotted", linewidth = 1.3) +
  geom_point(data = low_elev, color = "#7f0000", size = 2.3) +
  annotate(
    "text",
    x = as.Date("2001-03-01"),
    y = 3493,
    label = "Minimum power pool (~3,490 ft)",
    hjust = 0,
    color = "#7f0000",
    size = 3.3
  ) +
  annotate(
    "text",
    x = as.Date("2001-03-01"),
    y = 3528,
    label = "Operational stress zone",
    hjust = 0,
    color = "#a63603",
    size = 3.3
  ) +
  annotate(
    "text",
    x = low_elev$datetime,
    y = low_elev$elevation_ft - 9,
    label = paste0("Low point: ", round(low_elev$elevation_ft, 0), " ft\n", format(low_elev$datetime, "%Y-%m")),
    color = "#2b2b2b",
    size = 3.2,
    vjust = 1
  ) +
  scale_x_date(date_breaks = "4 years", date_labels = "%Y") +
  coord_cartesian(ylim = c(3460, 3715)) +
  labs(
    title = "Lake Powell Elevation",
    subtitle = "Monthly means, 2000-present",
    x = NULL,
    y = "Elevation (ft)"
  ) +
  theme_minimal(base_size = 11) +
  theme(
    plot.title = element_text(face = "bold"),
    panel.grid.minor = element_blank(),
    panel.grid.major.x = element_blank(),
    plot.background = element_rect(fill = "white", color = NA),
    panel.background = element_rect(fill = "white", color = NA)
  )

p2 <- ggplot(release, aes(x = datetime, y = total_release_cfs)) +
  geom_line(color = "#1b7837", linewidth = 2.1, lineend = "round") +
  geom_hline(yintercept = 7000, color = "#762a83", linetype = "dotted", linewidth = 1.2) +
  geom_point(data = latest_release, color = "#1b7837", size = 2.4) +
  annotate(
    "text",
    x = as.Date("2001-03-01"),
    y = 7300,
    label = "Low-release zone",
    color = "#542788",
    size = 3.2,
    hjust = 0
  ) +
  annotate(
    "text",
    x = latest_release$datetime,
    y = latest_release$total_release_cfs + 350,
    label = paste0("Latest: ", comma(round(latest_release$total_release_cfs, 0)), " cfs\n", format(latest_release$datetime, "%Y-%m")),
    color = "#2b2b2b",
    size = 3.2,
    vjust = 0
  ) +
  scale_x_date(date_breaks = "4 years", date_labels = "%Y") +
  scale_y_continuous(labels = comma) +
  labs(
    title = "Lake Powell Total Release",
    subtitle = "Monthly means, 2000-present",
    x = NULL,
    y = "Total release (cfs)"
  ) +
  theme_minimal(base_size = 11) +
  theme(
    plot.title = element_text(face = "bold"),
    panel.grid.minor = element_blank(),
    panel.grid.major.x = element_blank(),
    plot.background = element_rect(fill = "white", color = NA),
    panel.background = element_rect(fill = "white", color = NA)
  )

p3 <- ggplot(utah_counties) +
  geom_sf(aes(fill = alfalfa_tons_2022), color = "white", linewidth = 0.25) +
  scale_fill_gradientn(
    colours = c("#f7fcf5", "#c7e9c0", "#74c476", "#238b45", "#00441b"),
    labels = label_number(scale_cut = cut_short_scale()),
    name = "2022 alfalfa tons"
  ) +
  annotate(
    "label",
    x = -109.0,
    y = 42.0,
    label = paste(
      "Top counties in 2022",
      top_county_text,
      sep = "\n"
    ),
    hjust = 0,
    vjust = 1,
    size = 3.0,
    label.size = 0.15,
    fill = "white",
    color = "#222222"
  ) +
  labs(
    title = "Utah County Alfalfa Exposure",
    subtitle = "County production in tons, 2022 Census",
    caption = "County data are from the 2022 Census of Agriculture."
  ) +
  coord_sf(xlim = c(-114.2, -108.7), ylim = c(36.9, 42.2), expand = FALSE) +
  theme_void(base_size = 11) +
  theme(
    plot.title = element_text(face = "bold", hjust = 0),
    plot.subtitle = element_text(hjust = 0, margin = margin(b = 6)),
    plot.caption = element_text(size = 8.7, color = "#555555", hjust = 0, margin = margin(t = 8)),
    plot.background = element_rect(fill = "white", color = NA),
    panel.background = element_rect(fill = "white", color = NA),
    legend.position.inside = c(0.18, 0.18),
    legend.position = "inside",
    legend.title = element_text(size = 9.5),
    legend.text = element_text(size = 8)
  )

timeseries_plot <- p1 / p2 +
  plot_annotation(
    title = "Lake Powell Elevation and Total Release",
    subtitle = "A CAT-style framing: hydrologic stress becomes more actionable when paired with the system's operating response.",
    theme = theme(
      plot.title = element_text(face = "bold", size = 19),
      plot.subtitle = element_text(size = 11.5, margin = margin(b = 8))
    )
  )

map_plot <- p3 +
  plot_annotation(
    title = "Utah County Alfalfa Exposure",
    subtitle = "County production in tons highlights where irrigation-dependent agricultural exposure is concentrated.",
    theme = theme(
      plot.title = element_text(face = "bold", size = 19),
      plot.subtitle = element_text(size = 11.5, margin = margin(b = 8))
    )
  )

ggsave(timeseries_png, timeseries_plot, width = 11, height = 9, dpi = 320, bg = "white")
ggsave(timeseries_pdf, timeseries_plot, width = 11, height = 9, bg = "white")
ggsave(map_png, map_plot, width = 10, height = 8, dpi = 320, bg = "white")
ggsave(map_pdf, map_plot, width = 10, height = 8, bg = "white")
