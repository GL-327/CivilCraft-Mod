package com.civilcraft.core.death;

/**
 * Where one player's death question stands: whether the menu has to be tried again, whether it is on their screen, and when the
 * time they have to answer may start. It holds no game objects and counts in server ticks, so the rules can be tested.
 */
final class Question {
	/** Tries that find the menu will not open before the player is told in chat and their time starts anyway. */
	static final int GIVE_UP_TRIES = 6;
	/** Ticks of an open menu that nothing was done in, before a Bedrock player has it sent again, one wait for each time. */
	private static final int[] RESEND_AFTER = {100, 300, 600};
	private static final int RETRY_STEP = 10;
	private static final int RETRY_MOST = 100;

	private long nextTry;
	private int tries;
	private int closes;
	private boolean open;
	private long openedAt;
	private int resends;
	private boolean touched;
	private boolean told;
	private boolean clockStarted;
	private boolean everOpened;

	Question(long now, int delay) {
		nextTry = now + delay;
	}

	/** Whether the menu is to be tried now. */
	boolean due(long now) {
		return !open && now >= nextTry;
	}

	boolean open() {
		return open;
	}

	/** The result of a try. A menu that did not open is tried again a little later each time, up to a limit. */
	void attempted(long now, boolean opened) {
		tries++;
		if (opened) {
			open = true;
			everOpened = true;
			openedAt = now;
		} else {
			nextTry = now + retryDelay(tries);
		}
	}

	/** The menu went away with no answer. It is tried again, a little later each time it goes. */
	void closed(long now) {
		open = false;
		closes++;
		nextTry = now + retryDelay(closes);
	}

	/** The player pressed something in the menu, so it is on their screen. */
	void touched() {
		touched = true;
	}

	/**
	 * Whether an open menu should be closed and opened again: for a client that took the packet and showed nothing, which is
	 * only known for Bedrock. Never once the player has pressed anything, and at most as often as there are waits listed.
	 */
	boolean resend(long now, boolean bedrock) {
		if (!bedrock || !open || touched || resends >= RESEND_AFTER.length || now - openedAt < RESEND_AFTER[resends]) {
			return false;
		}
		resends++;
		return true;
	}

	/** True once, on the first try: the chat line with the commands goes out then, so it is read even if the menu is not seen. */
	boolean tell() {
		boolean first = !told;
		told = true;
		return first;
	}

	/** True once the player has had the question in front of them: the menu opened, or it would not and they were told. */
	boolean startClock() {
		if (clockStarted || !(everOpened || tries >= GIVE_UP_TRIES && told)) {
			return false;
		}
		clockStarted = true;
		return true;
	}

	/** Whether the menu has failed to open so often that it is given up on. */
	boolean gaveUp() {
		return !everOpened && tries >= GIVE_UP_TRIES;
	}

	static int retryDelay(int count) {
		return Math.min(RETRY_STEP * Math.max(1, count), RETRY_MOST);
	}
}
