package com.civilcraft.items.ability.city;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** Who has lost interest and for how long. Times are ticks since the bell rang. Nothing here knows the game. */
final class Calm {
	static final int LONG = 80;
	/** A boss only looks up. */
	static final int BOSS = 20;

	private final Map<UUID, Integer> until = new HashMap<>();

	void calm(UUID id, boolean boss) {
		until.put(id, boss ? BOSS : LONG);
	}

	boolean isCalm(UUID id, int age) {
		return age < until.getOrDefault(id, 0);
	}

	/** Somebody hit it, and nothing sleeps through that. Returns whether it was calm. */
	boolean wake(UUID id, int age) {
		boolean was = isCalm(id, age);
		until.remove(id);
		return was;
	}

	/** Whether anybody is still calm. */
	boolean goesOn(int age) {
		return until.values().stream().anyMatch(end -> age < end);
	}

	int count() {
		return until.size();
	}
}
