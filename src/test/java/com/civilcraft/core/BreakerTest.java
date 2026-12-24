package com.civilcraft.core;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class BreakerTest {
	@BeforeEach
	@AfterEach
	void clean() {
		Tasks.clear();
	}

	@Test
	void aPartIsTheFirstTwoPackagesUnderTheMod() {
		assertEquals("world.copies", Breaker.systemOf(com.civilcraft.world.copies.Copy.class));
		assertEquals("skills", Breaker.systemOf(com.civilcraft.skills.XpRebase.class));
		assertEquals("core", Breaker.systemOf(Breaker.class));
		assertEquals("mod", Breaker.systemOf(com.civilcraft.CivilCraft.class));
		assertEquals("other", Breaker.systemOf(String.class));
	}

	@Test
	void theTenthFailureInAMinuteTripsThePartOnce() {
		for (int i = 0; i < Breaker.LIMIT - 1; i++) {
			Breaker.Verdict verdict = Breaker.failed("fishing", i * 10);
			assertEquals(i == 0 ? Breaker.Verdict.FIRST : Breaker.Verdict.AGAIN, verdict);
		}
		assertFalse(Breaker.isTripped("fishing"));
		assertEquals(Breaker.Verdict.TRIPPED, Breaker.failed("fishing", 100));
		assertTrue(Breaker.isTripped("fishing"));
		assertEquals(Breaker.Verdict.AGAIN, Breaker.failed("fishing", 101));
		assertFalse(Breaker.isTripped("economy"));
	}

	@Test
	void failuresSpreadOverTimeNeverTrip() {
		for (int i = 0; i < 100; i++) {
			Breaker.failed("slayer", i * (Breaker.WINDOW_TICKS / 5L));
		}
		assertFalse(Breaker.isTripped("slayer"));
	}

	@Test
	void aResetPartCountsFromNothing() {
		for (int i = 0; i < Breaker.LIMIT; i++) {
			Breaker.failed("tutorial", i);
		}
		assertTrue(Breaker.reset("tutorial"));
		assertFalse(Breaker.isTripped("tutorial"));
		assertFalse(Breaker.reset("tutorial"));
		for (int i = 0; i < Breaker.LIMIT - 1; i++) {
			Breaker.failed("tutorial", 50 + i);
		}
		assertFalse(Breaker.isTripped("tutorial"));
	}

	@Test
	void aBrokenRepeatingTaskStopsAfterTenFailuresAndRunsAgainAfterAReset() {
		AtomicInteger runs = new AtomicInteger();
		Tasks.every(1, () -> {
			runs.incrementAndGet();
			throw new IllegalStateException("broken");
		});
		for (int i = 0; i < 40; i++) {
			Tasks.advance();
		}
		assertEquals(Breaker.LIMIT, runs.get());
		assertTrue(Breaker.isTripped("core"));
		Breaker.reset("core");
		Tasks.advance();
		Tasks.advance();
		assertTrue(runs.get() > Breaker.LIMIT);
	}

	@Test
	void aOneShotTaskStillRunsWhileItsPartIsPaused() {
		Breaker.failed("core", 0);
		for (int i = 0; i < Breaker.LIMIT; i++) {
			Breaker.failed("core", i);
		}
		AtomicInteger ran = new AtomicInteger();
		Tasks.later(1, ran::incrementAndGet);
		Tasks.advance();
		assertEquals(1, ran.get());
	}
}
