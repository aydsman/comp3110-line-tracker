package edu.comp3110.linetracker;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Objects;

/** Complete old-to-new mapping rows shared by CLI and desktop consumers. */
public final class TableMappingFormatter {
  public static final int UNMATCHED = -1;
  private static final String HEADER = "Old file line | New file line\n";

  private TableMappingFormatter() {}

  public record Row(int oldLine, int newLine) {}

  /**
   * Projects a pipeline-validated result into immutable rows sorted by original old and new number.
   * Each split contributes all of its targets. Only a deleted old line gets an unmatched row.
   * New-only lines are available separately in {@link MappingResult#added()}.
   */
  public static List<Row> rows(MappingResult result) {
    Objects.requireNonNull(result, "result");
    var rows = new ArrayList<Row>();
    for (Match match : result.matches()) {
      int oldLine = match.oldLines().get(0);
      for (int newLine : match.newLines()) {
        rows.add(new Row(oldLine, newLine));
      }
    }
    for (int deleted : result.deleted()) {
      rows.add(new Row(deleted, UNMATCHED));
    }
    rows.sort(Comparator.comparingInt(Row::oldLine).thenComparingInt(Row::newLine));
    return List.copyOf(rows);
  }

  /** Formats the table with LF endings, including the header when the old file is empty. */
  public static String format(MappingResult result) {
    var table = new StringBuilder(HEADER);
    int width = "Old file line".length();
    for (Row row : rows(result)) {
      String old = Integer.toString(row.oldLine());
      table
          .append(old)
          .append(" ".repeat(width - old.length()))
          .append(" | ")
          .append(row.newLine())
          .append('\n');
    }
    return table.toString();
  }
}
