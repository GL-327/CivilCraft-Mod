package com.civilcraft.items.ability.city;

import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.jspecify.annotations.Nullable;

/** Six stars and who they fall on: everybody near gets one before anybody gets two, the nearest first. Nothing here knows the game. */
final class StarPicks {
	static final int STARS = 6;

	/** Somebody a star could fall on and how far they are from the sky. */
	record Mark(UUID id, double distance) {
	}

	private final Map<UUID, Integer> given = new HashMap<>();
	private int fallen;

	/** Takes the next star out of the sky. Null when none is left or nobody is near, and then it stays up there. */
	@Nullable UUID next(List<Mark> near) {
		if (fallen >= STARS || near.isEmpty()) {
			return null;
		}
		Mark mark = near.stream().min(Comparator.comparingInt((Mark each) -> given.getOrDefault(each.id(), 0)).thenComparingDouble(Mark::distance)).orElseThrow();
		given.merge(mark.id(), 1, Integer::sum);
		fallen++;
		return mark.id();
	}

	int left() {
		return STARS - fallen;
	}
}
