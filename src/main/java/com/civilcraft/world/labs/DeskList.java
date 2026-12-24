package com.civilcraft.world.labs;

import java.util.List;
import java.util.Objects;
import java.util.function.Function;
import java.util.function.Predicate;
import org.jspecify.annotations.Nullable;

/** Which copies a desk lists. A fixed list gives exactly those, in its own order. Otherwise every copy on a line, and one off the lines only once it is open. */
final class DeskList {
	private DeskList() {
	}

	static <T> List<T> listed(List<T> all, @Nullable List<String> only, Function<T, String> label, Predicate<T> offLine, Predicate<T> open) {
		if (only != null) {
			return only.stream().map(each -> all.stream().filter(copy -> label.apply(copy).equals(each)).findFirst().orElse(null)).filter(Objects::nonNull).toList();
		}
		return all.stream().filter(copy -> !offLine.test(copy) || open.test(copy)).toList();
	}
}
