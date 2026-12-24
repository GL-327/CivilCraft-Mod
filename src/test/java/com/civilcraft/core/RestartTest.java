package com.civilcraft.core;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class RestartTest {
	@Test
	void aTenMinuteCountdownSpeaksAtEachMarkAfterTheFirstAnnouncement() {
		assertEquals(List.of(300, 60, 30, 10), Restart.checkpoints(600));
		assertEquals(List.of(600, 300, 60, 30, 10), Restart.checkpoints(601));
	}

	@Test
	void aShortCountdownSkipsTheMarksItAlreadyPassed() {
		assertEquals(List.of(30, 10), Restart.checkpoints(60));
		assertEquals(List.of(10), Restart.checkpoints(30));
		assertEquals(List.of(), Restart.checkpoints(10));
	}

	@Test
	void timesAreSaidInPlainWords() {
		assertEquals("1 minute", Restart.words(60));
		assertEquals("5 minutes", Restart.words(300));
		assertEquals("30 seconds", Restart.words(30));
		assertEquals("90 seconds", Restart.words(90));
	}
}
