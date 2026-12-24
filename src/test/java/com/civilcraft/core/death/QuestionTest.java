package com.civilcraft.core.death;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class QuestionTest {
	@Test
	void itIsNotTriedBeforeTheFirstDelay() {
		Question question = new Question(100, 50);
		assertFalse(question.due(100));
		assertFalse(question.due(149));
		assertTrue(question.due(150));
	}

	@Test
	void aMenuThatDidNotOpenIsTriedAgainLaterEachTimeUpToALimit() {
		Question question = new Question(0, 0);
		long now = 0;
		int last = 0;
		for (int i = 0; i < 15; i++) {
			assertTrue(question.due(now));
			question.attempted(now, false);
			assertFalse(question.due(now));
			int wait = Question.retryDelay(i + 1);
			assertTrue(wait >= last);
			last = wait;
			assertFalse(question.due(now + wait - 1));
			assertTrue(question.due(now + wait));
			now += wait;
		}
		assertEquals(100, last);
	}

	@Test
	void anOpenMenuIsNotTriedAgain() {
		Question question = new Question(0, 0);
		question.attempted(0, true);
		assertTrue(question.open());
		assertFalse(question.due(10_000));
	}

	@Test
	void aMenuClosedWithNoAnswerIsAskedAgain() {
		Question question = new Question(0, 0);
		question.attempted(0, true);
		question.closed(40);
		assertFalse(question.open());
		assertFalse(question.due(40));
		assertTrue(question.due(40 + Question.retryDelay(1)));
		question.attempted(60, true);
		assertTrue(question.open());
	}

	@Test
	void theChatLineGoesOutOnceOnTheFirstTry() {
		Question question = new Question(0, 0);
		assertTrue(question.tell());
		assertFalse(question.tell());
	}

	@Test
	void theClockStartsOnceTheMenuHasOpened() {
		Question question = new Question(0, 0);
		question.tell();
		question.attempted(0, false);
		assertFalse(question.startClock());
		question.attempted(10, true);
		assertTrue(question.startClock());
		assertFalse(question.startClock());
	}

	@Test
	void theClockStartsWhenTheMenuWillNotOpenAndThePlayerHasBeenToldInChat() {
		Question question = new Question(0, 0);
		question.tell();
		for (int i = 0; i < Question.GIVE_UP_TRIES - 1; i++) {
			question.attempted(i, false);
			assertFalse(question.startClock());
			assertFalse(question.gaveUp());
		}
		question.attempted(100, false);
		assertTrue(question.gaveUp());
		assertTrue(question.startClock());
	}

	@Test
	void aMenuThatOpenedOnceIsNeverGivenUpOn() {
		Question question = new Question(0, 0);
		question.attempted(0, true);
		question.closed(5);
		for (int i = 0; i < 20; i++) {
			question.attempted(10 + i, false);
		}
		assertFalse(question.gaveUp());
	}

	@Test
	void aBedrockMenuNobodyHasPressedIsSentAgainAfterAWaitAFewTimes() {
		Question question = new Question(0, 0);
		question.attempted(0, true);
		assertFalse(question.resend(99, true));
		assertTrue(question.resend(100, true));
		assertFalse(question.resend(101, true));
		assertFalse(question.resend(299, true));
		assertTrue(question.resend(300, true));
		assertTrue(question.resend(600, true));
		assertFalse(question.resend(100_000, true));
	}

	@Test
	void aJavaMenuIsNeverSentAgainWhileItIsOpen() {
		Question question = new Question(0, 0);
		question.attempted(0, true);
		assertFalse(question.resend(100_000, false));
	}

	@Test
	void aMenuThePlayerHasPressedIsNeverSentAgain() {
		Question question = new Question(0, 0);
		question.attempted(0, true);
		question.touched();
		assertFalse(question.resend(100_000, true));
	}

	@Test
	void aClosedMenuIsNotResent() {
		Question question = new Question(0, 0);
		question.attempted(0, true);
		question.closed(10);
		assertFalse(question.resend(100_000, true));
	}
}
