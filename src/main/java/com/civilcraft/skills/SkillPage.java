package com.civilcraft.skills;

import com.civilcraft.core.config.Config;
import com.civilcraft.core.gui.Confirm;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Menu;
import com.civilcraft.core.gui.Panel;
import com.civilcraft.core.text.Txt;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Items;

/**
 * One skill as a tree. The milestones run along the middle row as a spine that fills up to the player's level, with
 * option A above each one and option B below, joined to it by a connector. Four milestones show at a time; arrows at the
 * ends of the spine scroll the rest. The bottom row holds the skill's summary and tools.
 */
final class SkillPage extends Menu {
	/** Milestones in view at once: columns 1, 3, 5 and 7, with the spine between them. */
	private static final int VISIBLE = 4;
	private static final int SCROLL_STEP = 2;
	private static final int ROW_A = 0;
	private static final int ROW_SPINE = 2;
	private static final int ROW_B = 4;

	private final Skill skill;
	private int offset;

	SkillPage(ServerPlayer player, Skill skill) {
		this(player, skill, -1);
	}

	private SkillPage(ServerPlayer player, Skill skill, int offset) {
		super(player, String.format("&#%06x", skill.color) + skill.displayName, 6);
		this.skill = skill;
		retitle(String.format("&#%06x", skill.color) + skill.displayName);
		this.offset = offset >= 0 ? offset : firstInView(Skills.data(player), skill);
	}

	/** Scrolls so that the first milestone still waiting for a pick, or the last one reached, is in view. */
	private static int firstInView(SkillData data, Skill skill) {
		int target = 0;
		for (int i = 0; i < Perk.MILESTONES.length; i++) {
			if (data.level(skill) >= Perk.MILESTONES[i]) {
				target = i;
				if (data.chosenAt(skill, Perk.MILESTONES[i]) == null) {
					break;
				}
			}
		}
		return maxOffset(Math.max(0, target - 1) / SCROLL_STEP * SCROLL_STEP);
	}

	private static int maxOffset(int offset) {
		return Math.clamp(offset, 0, Perk.MILESTONES.length - VISIBLE);
	}

	@Override
	protected boolean framed() {
		return false;
	}

	/** The menu asks for its art once before this page knows its skill, and again after. */
	@Override
	protected char panel() {
		return skill == null ? Panel.plain(6) : Panel.skill(skill.ordinal());
	}

	@Override
	protected void draw() {
		SkillData data = Skills.data(player);
		int level = data.level(skill);
		int count = Perk.MILESTONES.length;
		for (int i = 0; i < VISIBLE; i++) {
			int index = offset + i;
			int milestone = Perk.MILESTONES[index];
			int column = 1 + i * 2;
			List<Perk> options = Perk.at(skill, milestone);
			set(ROW_SPINE * 9 + column, nodeIcon(data, milestone, level));
			for (Perk perk : options) {
				int row = perk.option == 0 ? ROW_A : ROW_B;
				int link = perk.option == 0 ? ROW_A + 1 : ROW_B - 1;
				set(row * 9 + column, perkIcon(data, perk), () -> pick(perk));
				set(link * 9 + column, connector(data, perk));
			}
			if (i < VISIBLE - 1) {
				spine(ROW_SPINE * 9 + column + 1, level, milestone, Perk.MILESTONES[index + 1]);
			}
		}
		if (offset > 0) {
			set(ROW_SPINE * 9, Icon.gui("prev").name("&eEarlier milestones").lore("&7Levels " + Perk.MILESTONES[0] + " to " + Perk.MILESTONES[offset - 1]), () -> scroll(-SCROLL_STEP));
		} else {
			spine(ROW_SPINE * 9, level, 0, Perk.MILESTONES[0]);
		}
		if (offset + VISIBLE < count) {
			set(ROW_SPINE * 9 + 8, Icon.gui("next").name("&eLater milestones").lore("&7Levels " + Perk.MILESTONES[offset + VISIBLE] + " to " + Perk.MILESTONES[count - 1]), () -> scroll(SCROLL_STEP));
		}
		drawTools(data);
		fill(Icon.blank());
	}

	private void scroll(int by) {
		offset = maxOffset(offset + by);
		refresh();
	}

	private void drawTools(SkillData data) {
		int row = bottom(0);
		backButton(row);
		set(row + 1, SkillsMenu.summary(player, skill, false));
		set(row + 2, sources());
		set(row + 3, perLevel());
		if (skill == Skill.MINING) {
			set(row + 4, Icon.of(Items.IRON_PICKAXE).name("&6Mining Licence").lore("&7Conveniences for people", "&7who mine a lot"), () -> com.civilcraft.licence.LicenceMenu.open(player));
		}
		SkillAbility skillAbility = SkillAbility.forSkill(skill);
		if (skillAbility != null) {
			set(row + 5, abilityIcon(data, skillAbility), () -> pickAbility(skillAbility));
		}
		set(row + 6, respecIcon(), this::respec);
		closeButton(row + 8);
	}

	/** A milestone on the spine: lit with the skill's own item once reached, grey with the level it needs before that. */
	private Icon nodeIcon(SkillData data, int milestone, int level) {
		if (level < milestone) {
			return Icon.gui("locked").name("&7Level " + milestone).lore("&cReach " + skill.displayName + " level " + milestone, "&7" + (milestone - level) + " more to go").count(milestone);
		}
		boolean picked = data.chosenAt(skill, milestone) != null;
		Icon icon = Icon.of(SkillsMenu.iconOf(skill)).name(String.format("&#%06x", skill.color) + "Level " + milestone)
			.lore(picked ? "&aPerk chosen" : "&eChoose one of the two perks").count(milestone);
		return picked ? icon : icon.glint();
	}

	/** Lights the spine between two milestones: green once the player has passed the second, amber on the way to it. The art under it is the dim one. */
	private void spine(int slot, int level, int from, int to) {
		if (level >= to) {
			set(slot, Icon.gui("path_h").name("&aReached").silent());
		} else if (level >= from) {
			set(slot, Icon.gui("spine_h").name("&eOn the way to level " + to).lore("&7" + (to - level) + " more to go").silent());
		}
	}

	/** The link from a level to one of its perks says how things stand: green is yours, amber is open to pick, then a lock or a cross. */
	private Icon connector(SkillData data, Perk perk) {
		if (data.has(perk)) {
			return Icon.gui("path_v").name("&aChosen").silent();
		}
		if (data.canChoose(perk)) {
			return Icon.gui("choice_open").name("&eYours to pick").silent();
		}
		return data.chosenAt(skill, perk.level) != null ? Icon.gui("choice_passed").name("&8Not taken").silent()
			: Icon.gui("choice_locked").name("&7Level " + perk.level).silent();
	}

	private Icon perkIcon(SkillData data, Perk perk) {
		boolean chosen = data.has(perk);
		boolean open = data.canChoose(perk);
		boolean sibling = !chosen && data.chosenAt(skill, perk.level) != null;
		List<String> lore = new ArrayList<>(SkillText.wrap("&7", perk.text));
		lore.add("");
		Icon icon;
		if (chosen) {
			lore.add("&aChosen (1 of 2 at Lv " + perk.level + ")");
			icon = Icon.of(PerkIcons.of(perk)).name("&a" + perk.name).glint();
		} else if (open) {
			lore.add("&eClick to choose &7(locks the other Lv " + perk.level + " choice)");
			icon = Icon.of(PerkIcons.of(perk)).name("&e" + perk.name);
		} else if (sibling) {
			lore.add("&8Not taken: you picked the other Lv " + perk.level + " choice.");
			lore.add("&8Respec to change.");
			icon = Icon.of(PerkIcons.of(perk)).name("&8" + perk.name);
		} else {
			lore.add("&cUnlocks at level " + perk.level);
			icon = Icon.of(PerkIcons.of(perk)).name("&7" + perk.name);
		}
		return icon.lore(lore);
	}

	private Icon abilityIcon(SkillData data, SkillAbility ability) {
		SkillAbility current = data.chosenAbility();
		List<String> lore = new ArrayList<>();
		lore.add("&6Skill Tree Ability &7(Pick 1 across all skills)");
		lore.add("");
		lore.addAll(SkillText.wrap("&7", ability.description));
		lore.add("&7Cooldown: &f" + ability.cooldownSeconds + "s &8| &7Use: &f/skill");
		lore.add("");
		if (current == ability) {
			lore.add("&aChosen as your sole Skill Tree Ability!");
			lore.add("&eClick to activate now");
			return Icon.of(ability.icon).glint().name("&a★ " + ability.name).lore(lore);
		}
		if (current != null) {
			lore.add("&cLocked: you already chose &f" + current.name);
			lore.add("&8You can only pick ONE Skill Tree Ability.");
			lore.add("&8Respec &f" + current.skill.displayName + " &8to switch.");
			return Icon.gui("locked").name("&8★ " + ability.name).lore(lore);
		}
		if (data.level(skill) < ability.unlockLevel) {
			lore.add("&cUnlocks at " + skill.displayName + " level " + ability.unlockLevel);
			return Icon.of(Items.COAL).name("&7★ " + ability.name).lore(lore);
		}
		lore.add("&eClick to choose as your ONE Skill Tree Ability");
		return Icon.of(ability.icon).name("&e★ " + ability.name).lore(lore);
	}

	private void pickAbility(SkillAbility ability) {
		SkillData data = Skills.data(player);
		if (data.chosenAbility() == ability) {
			close();
			SkillAbility.trigger(player);
			return;
		}
		if (!data.canChooseAbility(ability)) {
			return;
		}
		Confirm.ask(player, "&6Choose " + ability.name + "?", Icon.of(ability.icon).name("&e★ " + ability.name)
			.lore(SkillText.wrap("&7", ability.description))
			.lore("", "&cYou may only pick ONE Skill Tree Ability across all skills.", "&7Respec " + skill.displayName + " later to change."), () -> {
			if (SkillAbility.choose(player, ability) == Perks.Pick.DONE) {
				Txt.send(player, "&aSkill Tree Ability chosen: &6★ " + ability.name + " &7(activate with &f/skill&7)");
			}
			reopen();
		});
	}

	private void pick(Perk perk) {
		SkillData data = Skills.data(player);
		if (!data.canChoose(perk)) {
			return;
		}
		Confirm.ask(player, "&aChoose " + perk.name + "?", Icon.of(PerkIcons.of(perk)).name("&e" + perk.name)
			.lore(SkillText.wrap("&7", perk.text)).lore("", "&7Changing it later means a respec."), () -> {
			if (Perks.choose(player, perk) == Perks.Pick.DONE) {
				Txt.send(player, "&aPerk chosen: &f" + perk.name);
			}
			reopen();
		});
	}

	private void respec() {
		long cost = Perks.respecCost(player);
		String price = cost == 0 ? "&aFree this time" : "&6" + Txt.num(cost) + " coins";
		Confirm.ask(player, "&cRespec " + skill.displayName + "?", Icon.of(Items.ANVIL).name("&cClear every " + skill.displayName + " perk")
			.lore("&7You pick them again afterwards.", "", "&7Cost: " + price), () -> {
			if (Perks.respec(player, skill)) {
				Txt.send(player, "&a" + skill.displayName + " perks cleared.");
			} else {
				Txt.send(player, "&cYou need " + Txt.num(cost) + " coins in your purse.");
			}
			reopen();
		});
	}

	/** Back to the overview first, so the page opens with the overview behind it and Back still works. */
	private void reopen() {
		SkillsMenu.open(player);
		new SkillPage(player, skill, offset).open();
	}

	private Icon respecIcon() {
		long cost = Perks.respecCost(player);
		return Icon.of(Items.ANVIL).name("&cRespec").lore("&7Clear every " + skill.displayName + " perk",
			"&7and choose again.", "", cost == 0 ? "&aFree now, then every " + Config.get().skillFreeRespecDays + " days" : "&7Cost: &6" + Txt.num(cost) + " coins");
	}

	private Icon sources() {
		List<String> lore = new ArrayList<>();
		skill.sources.forEach(line -> lore.add("&7" + line));
		return Icon.of(Items.BOOK).name("&eWhere the XP comes from").lore(lore);
	}

	private Icon perLevel() {
		List<String> lore = new ArrayList<>();
		skill.perLevel.forEach((stat, value) -> lore.add(SkillText.statLine(stat, value) + " &7per level &8(" + Txt.num(value * SkillMath.MAX_LEVEL) + " at 50)"));
		if (skill.potionDuration > 0) {
			lore.add("&d+" + Txt.num(skill.potionDuration) + "% potion duration &7per level");
		}
		lore.add("");
		lore.add("&7A perk choice every 5 levels.");
		return Icon.of(Items.NETHER_STAR).name("&eWhat each level gives").lore(lore);
	}
}
