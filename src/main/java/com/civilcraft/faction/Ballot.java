package com.civilcraft.faction;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.UUID;

/** Somebody who wants in, and what the members of the faction have said. */
public final class Ballot {
	public enum Outcome {
		OPEN, PASSED, REFUSED
	}

	public String faction = "";
	public UUID applicant;
	public List<UUID> yes = new ArrayList<>();
	public List<UUID> no = new ArrayList<>();
	/** Whether the applicant wants in. A request is that by itself. An invitation waits for the applicant to accept. */
	public boolean agreed;
	public long until;

	/** Counts only those who are members now: someone who left takes their word with them. */
	public Outcome outcome(Collection<UUID> members) {
		int size = members.size();
		long said = yes.stream().filter(members::contains).count();
		long against = no.stream().filter(members::contains).count();
		if (against > size - FactionRules.needed(size)) {
			return Outcome.REFUSED;
		}
		return agreed && said >= FactionRules.needed(size) ? Outcome.PASSED : Outcome.OPEN;
	}

	/** A member's vote replaces what they said before. */
	public void vote(UUID member, boolean approve) {
		yes.remove(member);
		no.remove(member);
		(approve ? yes : no).add(member);
	}
}
