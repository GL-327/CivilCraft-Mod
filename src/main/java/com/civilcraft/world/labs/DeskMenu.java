package com.civilcraft.world.labs;

import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Menu;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.CustomItems;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyAccess;
import com.civilcraft.world.copies.CopyLog;
import com.civilcraft.world.station.Station;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Items;

/**
 * The desk's screen. Before the doorway runs it shows what the rebuild still wants. Once it runs it lists the copies on the user's
 * file, what each locked one still needs and its price, and the thin points they have found, and dials the one they pick.
 */
final class DeskMenu extends Menu {
	private static final int[] LIST = {10, 11, 12, 13, 14, 15, 16, 19, 20, 21, 22, 23, 24, 25, 28, 29, 30, 31, 32, 33, 34, 37, 38, 39, 40, 41, 42, 43};
	private static final int[] STEPS = {19, 20, 21, 22, 23, 24};

	private final Station station;
	private final Door door;
	private int page;
	private boolean unbolting;

	DeskMenu(ServerPlayer player, Station station, Door door) {
		super(player, "&8Computer Desk", 6);
		this.station = station;
		this.door = door;
	}

	@Override
	protected void draw() {
		ServerLevel level = player.level();
		Parts.Progress progress = Doors.progress(level, door);
		if (Parts.running(progress)) {
			drawList();
		} else {
			drawRebuild(progress);
		}
		if (door.only == null) {
			set(53, Icon.of(Items.IRON_BARS).name(unbolting ? "&cClick again to unbolt" : "&fUnbolt the desk").lore("&7Carry it to a base. It needs a ring", "&7built in front of it there, with cable,", "&7coolant and power, before it works."), () -> {
				if (unbolting) {
					player.closeContainer();
					Desk.unbolt(player, station, door);
				} else {
					unbolting = true;
					refresh();
				}
			});
		}
	}

	private void drawRebuild(Parts.Progress progress) {
		set(4, Icon.of(Items.COMPASS).name(progress.built() ? "&fThe doorway is built" : "&fThe ring lies in pieces").lore(
			"&7Each part is used close to where it goes.", "&7A pale outline shows what is still missing.", "&7Click a part here and it goes in by itself."));
		Parts.Step[] steps = Parts.Step.values();
		List<Parts.Step> open = Parts.open(progress);
		for (int i = 0; i < steps.length; i++) {
			Parts.Step step = steps[i];
			int wanted = Parts.wanted(step, progress);
			if (step == Parts.Step.START) {
				boolean ready = open.contains(step);
				set(STEPS[i], Icon.of(ready ? Items.LEVER : Items.DYE.gray()).name(ready ? "&eStart it up" : "&7Start it up").lore(Doors.starting(door)
					? new String[] {"&7It is starting."} : ready ? new String[] {"&7Everything is in.", "", "&eClick to start"} : new String[] {"&7Everything else has to be in first."}), () -> {
					if (open.contains(Parts.Step.START)) {
						player.closeContainer();
						Doors.start(player, door);
					}
				});
				continue;
			}
			String part = CustomItems.exists(step.part) ? CustomItems.get(step.part).name() : step.part;
			List<String> lore = new ArrayList<>();
			boolean fits = wanted > 0 && open.contains(step) && !Doors.carried(player, step).isEmpty();
			if (wanted == 0) {
				lore.add("&aDone.");
			} else {
				lore.add("&7Still wanted: &f" + wanted + " " + part);
				Parts.Step first = Parts.waitsOn(step, progress);
				if (first != null) {
					lore.add("&c" + first.text + " first.");
				}
			}
			if (fits) {
				lore.add("");
				lore.add("&eClick to put one in");
			}
			set(STEPS[i], (wanted == 0 ? Icon.of(Items.DYE.lime()) : CustomItems.exists(step.part) ? Icon.of(CustomItems.stack(step.part, 1)) : Icon.of(Items.PAPER))
				.name((wanted == 0 ? "&a" : "&f") + step.text).lore(lore), () -> {
				if (Doors.fitFromBag(player, door, step)) {
					refresh();
				}
			});
		}
	}

	private void drawList() {
		Copy dialled = door.dialled == null ? null : Copies.byLabel(door.dialled);
		set(4, Icon.of(Items.ENDER_EYE).name(dialled == null ? "&bThe doorway is running" : "&bSet for " + dialled.title()).lore(dialled == null
			? new String[] {"&7Pick a copy to dial it."} : new String[] {"&7Walk through the ring to go."}));
		List<Copy> listed = Doors.listed(player, door);
		int pages = Math.max(1, (listed.size() + LIST.length - 1) / LIST.length);
		page = Math.floorMod(page, pages);
		for (int i = 0; i < LIST.length; i++) {
			int index = page * LIST.length + i;
			if (index >= listed.size()) {
				break;
			}
			Copy copy = listed.get(index);
			set(LIST[i], icon(copy, copy == dialled), () -> pick(copy));
		}
		if (pages > 1) {
			set(50, Icon.of(Items.ARROW).name("&fMore").lore("&7Page " + (page + 1) + " of " + pages), () -> {
				page++;
				refresh();
			});
		}
		set(49, thinPoints());
		if (dialled != null) {
			set(45, Icon.of(Items.BARRIER).name("&fHang up").lore("&7The film goes out and the ring stands open."), () -> {
				Doors.hangUp(door);
				refresh();
			});
		}
	}

	private Icon icon(Copy copy, boolean dialled) {
		List<String> lore = new ArrayList<>();
		lore.add(copy.uncounted() ? "&7The system has no reading." : "&7Copy " + copy.label + " &8| &7warp &f" + copy.warp() + "%");
		lore.add("&7Mobs near level &f" + copy.mobLevel());
		lore.add("");
		if (dialled) {
			lore.add("&bDialled now. Walk through the ring.");
			return Icon.of(Items.END_CRYSTAL).glint().name(copy.tint() + copy.title()).lore(lore);
		}
		if (door.only != null) {
			lore.add("&eClick to dial");
			return Icon.of(Items.ENDER_EYE).name(copy.tint() + copy.title()).lore(lore);
		}
		CopyAccess.State state = CopyAccess.state(player, copy);
		if (state == CopyAccess.State.OPEN) {
			lore.add("&eClick to dial");
			return Icon.of(Items.ENDER_EYE).name(copy.tint() + copy.title()).lore(lore);
		}
		if (state == CopyAccess.State.READY) {
			lore.add("&7It opens for:");
			lore.addAll(CopyAccess.price(copy).lines(player));
			lore.add("");
			lore.add(CopyAccess.price(copy).met(player) ? "&eClick to pay and dial" : "&cYou do not have all of it.");
			return Icon.of(Items.ENDER_PEARL).name(copy.tint() + copy.title()).lore(lore);
		}
		lore.add("&cIt is not on your file yet.");
		CopyAccess.needs(player, copy).forEach(need -> lore.add((need.met() ? "&a" : "&c") + need.text()));
		if (!CopyAccess.price(copy).lines(player).isEmpty()) {
			lore.add("&7Then it opens for:");
			lore.addAll(CopyAccess.price(copy).lines(player));
		}
		return Icon.gui("locked").name("&7" + copy.title()).lore(lore);
	}

	private Icon thinPoints() {
		List<String> lore = new ArrayList<>();
		for (Copy copy : Copies.all()) {
			if (CopyLog.foundThinPoint(player, copy)) {
				Copy next = Copies.next(copy);
				lore.add("&f" + copy.title() + (next == null ? "" : " &7shows &f" + next.title()));
			}
		}
		if (lore.isEmpty()) {
			lore.add("&7None found yet. Every copy has one.");
		}
		return Icon.of(Items.SPYGLASS).name("&fThin points you have found").lore(lore);
	}

	private void pick(Copy copy) {
		if (door.only == null && CopyAccess.state(player, copy) == CopyAccess.State.LOCKED) {
			return;
		}
		String why = Doors.dial(player, door, copy);
		if (why != null) {
			Txt.actionBar(player, "&c" + why);
			return;
		}
		player.closeContainer();
		Txt.actionBar(player, "&bThe ring is set for " + copy.title() + ". Walk through.");
	}
}
