package com.civilcraft.tutorial;

import java.util.Random;
import org.jspecify.annotations.Nullable;

/** How a player moves through the steps. Nothing here needs a running game. */
final class Flow {
	/** What to do about a player who joins. */
	enum Start {
		/** Put them in the tutorial. */
		BEGIN,
		/** Mark them as not needing it. */
		SKIP,
		/** Already decided, or the tutorial is off. */
		NOTHING
	}

	private Flow() {
	}

	static boolean running(TutorialData data) {
		return TutorialData.ACTIVE.equals(data.state);
	}

	static boolean paused(TutorialData data) {
		return TutorialData.PAUSED.equals(data.state);
	}

	/**
	 * Only a player the tutorial has not met is decided on: a new one begins and one who already has progress is left alone. A
	 * player who ended it or finished it is never put back in.
	 */
	static Start onJoin(TutorialData data, boolean hasProgress, boolean enabled) {
		if (!TutorialData.UNSET.equals(data.state) || !enabled) {
			return Start.NOTHING;
		}
		return hasProgress ? Start.SKIP : Start.BEGIN;
	}

	static void skip(TutorialData data) {
		data.state = TutorialData.EXISTING;
	}

	/** Starts from the first step with a prize rolled. The practice coins are handed over later, at the auction step. */
	static void begin(TutorialData data, Random random) {
		data.state = TutorialData.ACTIVE;
		data.step = Steps.first().id();
		data.coins = 0;
		data.bought = false;
		data.prizeTaken = false;
		data.prize = PrizeRoll.roll(random).id();
	}

	/** Starts from a step in the middle, for one part of the walk again. A step inside the copy starts at the doorway. */
	static void beginAt(TutorialData data, String id, Random random) {
		begin(data, random);
		Step step = Steps.byId(id);
		if (step != null) {
			data.step = step.place() == Step.Place.COPY ? Steps.THROUGH : step.id();
		}
	}

	/**
	 * Stops for now and keeps the step. The practice coins go and are handed over again at the auction step. Somebody who stops inside
	 * the copy is taken home, so they carry on at the doorway.
	 */
	static boolean pause(TutorialData data) {
		if (!running(data)) {
			return false;
		}
		if (current(data).place() == Step.Place.COPY) {
			data.step = Steps.THROUGH;
		}
		data.state = TutorialData.PAUSED;
		TutorialPurse.clear(data);
		return true;
	}

	/** Takes up again where {@link #pause} left it. */
	static boolean carryOn(TutorialData data) {
		if (!paused(data)) {
			return false;
		}
		data.state = TutorialData.ACTIVE;
		return true;
	}

	/** Goes back to the step before. Before the auction the prize can be bought again, though it is never handed over twice. False with nothing before it. */
	static boolean back(TutorialData data, boolean inCopy) {
		Step before = running(data) ? Steps.before(current(data), inCopy) : null;
		if (before == null) {
			return false;
		}
		data.step = before.id();
		if (Steps.beforeTheAuction(before)) {
			data.bought = false;
			data.prizeTaken = false;
			TutorialPurse.clear(data);
		}
		return true;
	}

	/**
	 * Whether a player on this step has gone out of the copy while the step still has them in it: home through the gate, by dying or by
	 * a command. {@code started} is whether they were on the step in the copy already, since the way in takes a moment.
	 */
	static boolean leftTheCopy(Step step, boolean started, boolean inCopy) {
		return started && !inCopy && step.place() == Step.Place.COPY;
	}

	/** From the hub: any player who is not in it may start. */
	static boolean mayStartFromHub(TutorialData data) {
		return !running(data);
	}

	static Step current(TutorialData data) {
		Step step = Steps.byId(data.step);
		return step == null ? Steps.first() : step;
	}

	/** Moves on. Returns the next step, or null when that was the last and the tutorial is done. */
	static @Nullable Step advance(TutorialData data, boolean copyOpen) {
		Step next = Steps.after(current(data), copyOpen);
		if (next == null) {
			data.state = TutorialData.DONE;
			data.step = "";
			TutorialPurse.clear(data);
			return null;
		}
		data.step = next.id();
		return next;
	}

	/**
	 * The step to carry on from when a player comes back. A saved step inside the copy needs them to be in it: standing anywhere
	 * else, they are home already and have only the last step left. A player found in the copy on a step outside it goes to the
	 * copy's first step if the saved one was before it and to the way home if it was after.
	 */
	static Step resume(TutorialData data, boolean inCopy) {
		Step step = current(data);
		boolean copyStep = step.place() == Step.Place.COPY;
		if (copyStep && !inCopy) {
			return Steps.byId(Steps.LAST);
		}
		if (!copyStep && inCopy) {
			int firstCopy = 0;
			while (Steps.ALL.get(firstCopy).place() != Step.Place.COPY) {
				firstCopy++;
			}
			return Steps.indexOf(step.id()) < firstCopy ? Steps.ALL.get(firstCopy) : Steps.byId("copy_home");
		}
		return step;
	}

	/** The command that leaves it. */
	static boolean end(TutorialData data) {
		if (!running(data) && !paused(data)) {
			return false;
		}
		data.state = TutorialData.ENDED;
		data.step = "";
		TutorialPurse.clear(data);
		return true;
	}

	/** Whether buying the prize hands the item over: once only, however many times the tutorial is walked. */
	static boolean prizeIsGiven(TutorialData data) {
		return !data.prizeGiven;
	}
}
