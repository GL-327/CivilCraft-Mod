package com.civilcraft.tutorial;

/** What is saved for a player, so leaving the server and coming back resumes at the same step. */
public final class TutorialData {
	/** Not decided yet: the player has not joined since the tutorial existed. */
	public static final String UNSET = "";
	public static final String ACTIVE = "active";
	/** Stopped for now. The step is kept, so the player can carry on from it. */
	public static final String PAUSED = "paused";
	public static final String DONE = "done";
	/** Left with the command. */
	public static final String ENDED = "ended";
	/** Had progress when the tutorial arrived, so it was not started for them. */
	public static final String EXISTING = "existing";

	public String state = UNSET;
	/** The id of the step they are on. */
	public String step = "";
	/** Practice coins. They have no use outside the tutorial's own auction house and are gone when the tutorial ends. */
	public int coins;
	/** What the auction house sells them: the item id chosen when the coins were handed over. Empty before that. */
	public String prize = "";
	/** Bought in this run. */
	public boolean bought;
	/** The item was handed over in this run. */
	public boolean prizeTaken;
	/** They have been given a prize once. A later run lets them practise buying but does not give another. */
	public boolean prizeGiven;
	/**
	 * Real ring segments and aperture leaves an earlier version lent for the practice ring. Nothing is lent any more, since the practice
	 * has parts of its own. What is still written down here is taken back the next time the player is seen.
	 */
	public int lentSegments;
	public int lentLeaves;
}
