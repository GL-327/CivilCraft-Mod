package com.civilcraft.licence;

import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Menu;
import com.civilcraft.core.text.Txt;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Items;

/** The Mining Licence as one straight track of grades, read left to right, seven to a page. */
public final class LicenceMenu extends Menu {
	private static final int PER_PAGE = 7;
	private static final int TRACK_ROW = 2;

	private int page;

	private LicenceMenu(ServerPlayer player, int page) {
		super(player, "&6Mining Licence", 6);
		this.page = page;
	}

	public static void open(ServerPlayer player) {
		new LicenceMenu(player, Math.min(pages() - 1, Licence.data(player).held / PER_PAGE)).open();
	}

	private static int pages() {
		return (LicenceGrade.values().length + PER_PAGE - 1) / PER_PAGE;
	}

	@Override
	protected void draw() {
		LicenceData data = Licence.data(player);
		LicenceGrade[] grades = LicenceGrade.values();
		set(4, Icon.of(Items.IRON_PICKAXE).name("&6Mining Licence")
			.lore("&7Blocks mined: &f" + Txt.num(data.mined), "&7Grades held: &f" + data.held + "&7 of " + grades.length,
				"", "&7Grades open in order. None of them changes", "&7what a block drops."));
		for (int i = 0; i < PER_PAGE; i++) {
			int index = page * PER_PAGE + i;
			if (index >= grades.length) {
				break;
			}
			LicenceGrade grade = grades[index];
			int column = 1 + i;
			set(TRACK_ROW * 9 + column, gradeIcon(data, grade), () -> click(grade));
			set((TRACK_ROW + 1) * 9 + column, switchIcon(data, grade), () -> flip(grade));
		}
		if (page > 0) {
			set(TRACK_ROW * 9, Icon.of(Items.ARROW).name("&ePrevious grades"), () -> turn(-1));
		}
		if (page < pages() - 1) {
			set(TRACK_ROW * 9 + 8, Icon.of(Items.ARROW).name("&eNext grades"), () -> turn(1));
		}
	}

	private void turn(int by) {
		page = Math.clamp(page + by, 0, pages() - 1);
		refresh();
	}

	private Icon gradeIcon(LicenceData data, LicenceGrade grade) {
		List<String> lore = new ArrayList<>(wrap(grade.text));
		lore.add("");
		Icon icon;
		if (data.holds(grade)) {
			lore.add("&aHeld");
			if (grade == LicenceGrade.COMPACTING || grade == LicenceGrade.LEAVE_BEHIND) {
				lore.add("&eClick to choose the " + (grade == LicenceGrade.COMPACTING ? "items" : "blocks"));
			}
			icon = Icon.of(Items.IRON_PICKAXE).name("&a" + grade.number() + ". " + grade.displayName).glint();
		} else if (LicenceMath.canTake(data, grade)) {
			lore.add("&7Fee: &6" + Txt.num(grade.fee) + " coins");
			lore.add("&eClick to take up this grade");
			icon = Icon.of(Items.GOLDEN_PICKAXE).name("&e" + grade.number() + ". " + grade.displayName);
		} else if (!LicenceMath.reached(data, grade)) {
			lore.add("&cMine " + Txt.num(grade.mark - data.mined) + " more blocks");
			lore.add("&7Mark: " + Txt.num(grade.mark) + " blocks");
			icon = Icon.of(Items.STONE_PICKAXE).name("&8" + grade.number() + ". " + grade.displayName);
		} else {
			lore.add("&7Open the grade before this one first.");
			icon = Icon.of(Items.STONE_PICKAXE).name("&8" + grade.number() + ". " + grade.displayName);
		}
		return icon.lore(lore);
	}

	private Icon switchIcon(LicenceData data, LicenceGrade grade) {
		if (!data.holds(grade)) {
			return Icon.of(Items.CONCRETE.gray()).name("&8Switch").lore("&7Not held yet");
		}
		if (grade == LicenceGrade.COMPACTING) {
			return Icon.of(Items.CONCRETE.yellow()).name("&eSwitches per item")
				.lore("&7" + data.compact.size() + " of " + LicenceMath.COMPACTABLE.size() + " on", "&eClick to choose");
		}
		boolean on = data.on(grade);
		return Icon.of(on ? Items.CONCRETE.lime() : Items.CONCRETE.red()).name(on ? "&aOn" : "&cOff").lore("&7Click to switch");
	}

	private void click(LicenceGrade grade) {
		LicenceData data = Licence.data(player);
		if (data.holds(grade)) {
			if (grade == LicenceGrade.COMPACTING || grade == LicenceGrade.LEAVE_BEHIND) {
				LicenceListMenu.open(player, grade == LicenceGrade.COMPACTING);
			}
			return;
		}
		String why = Licence.take(player, grade);
		Txt.send(player, why == null ? "&aMining Licence grade " + grade.number() + ": &f" + grade.displayName + "&a." : "&c" + why);
		refresh();
	}

	private void flip(LicenceGrade grade) {
		LicenceData data = Licence.data(player);
		if (!data.holds(grade)) {
			return;
		}
		if (grade == LicenceGrade.COMPACTING || grade == LicenceGrade.LEAVE_BEHIND) {
			LicenceListMenu.open(player, grade == LicenceGrade.COMPACTING);
			return;
		}
		data.flip(grade);
		com.civilcraft.core.player.Profiles.of(player).markDirty();
		refresh();
	}

	private static List<String> wrap(String text) {
		List<String> lines = new ArrayList<>();
		StringBuilder line = new StringBuilder();
		for (String word : text.split(" ")) {
			if (line.length() + word.length() > 34) {
				lines.add("&7" + line);
				line.setLength(0);
			}
			line.append(line.length() == 0 ? "" : " ").append(word);
		}
		lines.add("&7" + line);
		return lines;
	}
}
