package com.civilcraft.skills;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.player.Profile;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Txt;
import com.civilcraft.economy.Coins;
import com.civilcraft.economy.Reason;
import com.civilcraft.level.LevelMath;
import com.civilcraft.level.PlayerLevels;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;

/**
 * The one-time cut of every player's skill XP that came with the lower XP of simple work. Each profile goes
 * through it once, when it loads, and is paid for the levels it lost. Levels are counted from the XP the player
 * earned themselves, so a team never pays one loss twice.
 */
public final class XpRebase {
	public static final String ID = "xp-2-0";
	public static final double FACTOR = XpTable.SIMPLE_SHARE;
	public static final long COINS_PER_LEVEL = 2_500;

	/** What a rebase did to one profile. */
	public record Outcome(int skillLevelsLost, int fileLevelsLost, int[] oldLevels, int[] newLevels, int oldFileLevel, int newFileLevel, int newFilePoints) {
		public long coins() {
			return (skillLevelsLost + (long) fileLevelsLost) * COINS_PER_LEVEL;
		}
	}

	private XpRebase() {
	}

	public static void init() {
		Profiles.onLoad(XpRebase::onLoad);
		ServerPlayerEvents.JOIN.register(player -> {
			SkillData data = Profiles.of(player).get(Skills.DATA);
			if (data.owed > 0) {
				payOwed(Profiles.of(player), data);
			}
			if (data.notice != null) {
				Txt.send(player, data.notice);
				data.notice = null;
				Profiles.of(player).markDirty();
			}
		});
	}

	/**
	 * Cuts the stored XP by FACTOR, releases the perk picks above the new levels and returns the levels before and after.
	 * Changes only the skill data; {@code oldFilePoints} is the saved file level count, or -1 if it was never counted.
	 */
	public static Outcome apply(SkillData data, int oldFilePoints) {
		int count = Skill.values().length;
		int[] before = new int[count];
		int[] after = new int[count];
		int lost = 0;
		for (Skill skill : Skill.values()) {
			int i = skill.ordinal();
			before[i] = SkillMath.levelFor(data.own(skill));
			// Levels already paid for stay paid, whatever the profile recorded before.
			data.rewarded.merge(skill.id, before[i], Math::max);
			Double xp = data.xp.get(skill.id);
			if (xp != null) {
				data.xp.put(skill.id, xp * FACTOR);
			}
			after[i] = SkillMath.levelFor(data.own(skill));
			lost += Math.max(0, before[i] - after[i]);
		}
		for (Iterator<Map.Entry<String, String>> it = data.perks.entrySet().iterator(); it.hasNext();) {
			String key = it.next().getKey();
			int colon = key.indexOf(':');
			Skill skill = colon < 0 ? null : Skill.byId(key.substring(0, colon));
			if (skill != null && Integer.parseInt(key.substring(colon + 1)) > after[skill.ordinal()]) {
				it.remove();
			}
		}
		SkillAbility ability = SkillAbility.byId(data.chosenAbility);
		if (ability != null && after[ability.skill.ordinal()] < ability.unlockLevel) {
			data.chosenAbility = null;
		}
		data.rebases.add(ID);
		data.invalidate();
		int oldLevel = oldFilePoints < 0 ? 1 : LevelMath.levelFor(oldFilePoints);
		int newPoints = oldFilePoints < 0 ? -1 : Math.max(0, oldFilePoints - lost * LevelMath.PER_SKILL_LEVEL);
		int newLevel = oldFilePoints < 0 ? 1 : LevelMath.levelFor(newPoints);
		return new Outcome(lost, Math.max(0, oldLevel - newLevel), before, after, oldLevel, newLevel, newPoints);
	}

	static void onLoad(Profile profile) {
		SkillData data = profile.get(Skills.DATA);
		if (data.owed > 0) {
			payOwed(profile, data);
		}
		if (!Config.get().xpRebase || data.rebases.contains(ID)) {
			return;
		}
		if (!hasXp(data)) {
			data.rebases.add(ID);
			profile.markDirty();
			return;
		}
		if (!Profiles.backup("xp-rebase")) {
			return;
		}
		UUID id = profile.id();
		Outcome outcome = apply(data, PlayerLevels.savedPoints(profile));
		if (outcome.newFilePoints() >= 0) {
			PlayerLevels.saveCount(profile, outcome.newFilePoints());
		}
		long coins = outcome.coins();
		data.owed += coins;
		payOwed(profile, data);
		data.notice = notice(outcome, coins) + (data.owed > 0 ? " " + Txt.num(data.owed) + " of it did not fit in your purse and is paid as soon as there is room." : "");
		profile.markDirty();
		CivilCraft.LOGGER.info("XP rebase {}: skill levels {} -> {}, file level {} -> {}, paid {} coins, {} owed", profile.name(),
			total(outcome.oldLevels()), total(outcome.newLevels()), outcome.oldFileLevel(), outcome.newFileLevel(), coins - data.owed, data.owed);
		Skills.refresh(id);
	}

	/** Whether there is anything to cut. Somebody new has nothing and is told nothing. */
	static boolean hasXp(SkillData data) {
		return data.xp.values().stream().anyMatch(xp -> xp > 0);
	}

	static long payable(long owed, long room) {
		return Math.max(0, Math.min(owed, room));
	}

	/** Pays what the purse has room for and keeps the rest owed. */
	static void payOwed(Profile profile, SkillData data) {
		long pay = payable(data.owed, Coins.room(profile.id()));
		if (pay <= 0) {
			return;
		}
		try {
			Coins.give(profile.id(), pay, Reason.XP_REBASE, "skill XP rebase");
			data.owed -= pay;
			profile.markDirty();
		} catch (RuntimeException e) {
			CivilCraft.LOGGER.error("Could not pay {} coins to {} for the skill XP rebase", pay, profile.name(), e);
		}
	}

	static String notice(Outcome outcome, long coins) {
		if (outcome.skillLevelsLost() == 0 && outcome.fileLevelsLost() == 0) {
			return "&6Skill XP is lower for simple work now, so everyone's skill XP was cut to match. You kept every level you had.";
		}
		StringBuilder text = new StringBuilder("&6Skill XP is lower for simple work now, so everyone's skill XP was cut to match and your levels were counted again. ");
		text.append("You lost ").append(outcome.skillLevelsLost()).append(" skill ").append(outcome.skillLevelsLost() == 1 ? "level" : "levels")
			.append(" and ").append(outcome.fileLevelsLost()).append(" file ").append(outcome.fileLevelsLost() == 1 ? "level" : "levels").append(". ");
		text.append(coins > 0 ? "You were paid " + Txt.num(coins) + " coins for them. " : "Nothing is owed for that. ");
		text.append("Perk picks above your new levels are free to pick again. Levels you were already paid for pay nothing a second time.");
		return text.toString();
	}

	private static int total(int[] levels) {
		int sum = 0;
		for (int level : levels) {
			sum += level;
		}
		return sum;
	}
}
