package com.civilcraft.core.selftest;

import com.civilcraft.core.Tasks;

/** A task that always fails, kept in a part of its own so a rehearsal can trip the circuit breaker without pausing anything real. */
public final class BreakerSelfTest {
	public static final String PART = "core.selftest";

	private BreakerSelfTest() {
	}

	public static void start() {
		Tasks.every(5, () -> {
			throw new IllegalStateException("This is the breaker rehearsal failing on purpose");
		});
	}
}
