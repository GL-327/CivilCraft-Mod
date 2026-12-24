package com.civilcraft.licence;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/** One player's Mining Licence: the blocks they have mined, the grades they hold and every switch. Saved with the profile. */
public final class LicenceData {
	/** Blocks mined over the player's whole time on site. */
	public long mined;
	/** How many grades are held. They open in order, so this is also the number of the last one. */
	public int held;
	/** Grade id to its switch; a grade that is held and has no entry is on. */
	public Map<String, Boolean> switches = new HashMap<>();
	/** Items whose compacting is on, by item id. */
	public Set<String> compact = new HashSet<>();
	/** Items that are never picked up, by item id. */
	public Set<String> leaveBehind = new HashSet<>();
	/** Raw items waiting to reach 160, by the id of the compacted item. */
	public Map<String, Integer> pockets = new HashMap<>();

	public boolean holds(LicenceGrade grade) {
		return held >= grade.number();
	}

	/** Whether a held grade is switched on. */
	public boolean on(LicenceGrade grade) {
		return holds(grade) && switches.getOrDefault(grade.id(), true);
	}

	public void flip(LicenceGrade grade) {
		switches.put(grade.id(), !on(grade));
	}
}
