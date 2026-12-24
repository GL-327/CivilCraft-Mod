package com.civilcraft.items.ability.city;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** Counts one attacker's hits on each target: one, two, three and from the start again. A pause that is too long starts it again as well. */
final class Calls {
	/** Six seconds from one hit to the next. */
	static final int WINDOW = 120;
	static final int LAST = 3;

	private record Count(int hits, long at) {
	}

	private final Map<UUID, Count> counts = new HashMap<>();

	/** Which hit the next one on this target would be, from 1 to {@link #LAST}. */
	int next(UUID target, long now) {
		Count count = counts.get(target);
		return count == null || now - count.at() > WINDOW ? 1 : count.hits() + 1;
	}

	/** Writes a hit down and says which one it was. After the last the target starts from the beginning. */
	int hit(UUID target, long now) {
		int call = next(target, now);
		counts.values().removeIf(count -> now - count.at() > WINDOW);
		if (call >= LAST) {
			counts.remove(target);
		} else {
			counts.put(target, new Count(call, now));
		}
		return call;
	}

	int targets() {
		return counts.size();
	}
}
