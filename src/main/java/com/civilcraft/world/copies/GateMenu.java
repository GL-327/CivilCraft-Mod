package com.civilcraft.world.copies;

import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Menu;
import com.civilcraft.core.text.Txt;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Items;
import org.jspecify.annotations.Nullable;

/** A doorway's desk: what it needs when it is broken, and where it can be turned to when it is not. Going there is a walk through the light. */
final class GateMenu extends Menu {
	private static final int[] STRAIGHT = {28, 29, 30, 31, 32, 33, 34, 37, 38, 39, 40, 41, 42, 43};
	private static final double REACH = 12;

	private final Gates.Gate gate;
	private final BlockPos at;
	private int page;

	GateMenu(ServerPlayer player, Gates.Gate gate, BlockPos at) {
		super(player, gate.repaired() ? "&dDoorway desk" : "&8Broken doorway", gate.repaired() ? 6 : 3);
		this.gate = gate;
		this.at = at;
	}

	@Override
	protected void draw() {
		if (gate.repaired()) {
			drawOpen();
		} else {
			drawBroken();
		}
	}

	private void drawBroken() {
		if (gate.kind() == Gates.Kind.DOWN && gate.copy().last()) {
			set(13, Icon.gui("locked").name("&7It leads nowhere").lore("&7The ring is cracked and the light is out.", "&7There is nothing on the other side to mend it to.", "&7There never was."));
			return;
		}
		String barred = Gates.barred(gate, player);
		Cost cost = Gates.repairs(gate, player);
		List<String> lore = new ArrayList<>(List.of("&7The ring is cracked and the light is out.", "&7Once it is mended it stays mended,", "&7for everybody.", "", "&7It needs:"));
		lore.addAll(cost.lines(player));
		lore.add("");
		lore.add(barred != null ? "&c" + barred : cost.met(player) ? "&eClick to repair it" : "&cYou do not have all of it.");
		set(13, Icon.of(Items.SMITHING_TABLE).name("&fRepair the tunnel").lore(lore.toArray(String[]::new)), () -> {
			if (near() && barred == null && cost.met(player)) {
				player.closeContainer();
				Gates.repair(gate, player, at);
			}
		});
	}

	private void drawOpen() {
		Copy here = Copies.of(player.level());
		Copy down = gate.onward();
		if (down != null) {
			set(11, way(down, "&bOn down"), () -> onDown(down));
		} else if (gate.kind() == Gates.Kind.ARRIVAL) {
			set(11, Icon.gui("locked").name("&7The way down is not here").lore("&7It is somewhere out in this copy,", "&7and something will be standing at it."));
		}
		set(13, Icon.of(Items.COMPASS).name(here == null ? "&fThe server world" : "&f" + here.title()).lore(
			here == null ? "&7The first copy. You live here." : here.uncounted() ? "&7The system has no reading." : "&7Warp &f" + here.warp() + "%",
			"&7Mobs near level &f" + (here == null ? "?" : here.mobLevel())));
		if (here != null) {
			Copy up = Copies.above(here);
			if (up != null && CopyLog.isOpen(player, up)) {
				set(15, way(up, "&aBack up"), () -> go(up, null));
			}
			set(up == null ? 15 : 16, Icon.of(Items.BELL).name("&6Home").lore("&7Back to where you left the server world.", "", "&eClick to turn the doorway there"), () -> {
				player.closeContainer();
				if (near()) {
					Gates.dial(gate, null);
					Txt.actionBar(player, "&6The doorway opens on home. &7Walk through.");
				}
			});
		}
		// A tunnel in the server world dials any copy open to you for nothing. One in a copy wants a piece of the ore of where you go.
		boolean wild = gate.kind() == Gates.Kind.WILD;
		Map<Copy, String> wakes = Trips.wakesNear(player);
		List<Copy> straight = Copies.all().stream().filter(copy -> copy != here && (CopyLog.isOpen(player, copy) || wakes.containsKey(copy)
			|| wild && CopyAccess.state(player, copy) == CopyAccess.State.READY)).toList();
		set(22, Icon.of(Items.PRISMARINE_CRYSTALS).name(wild ? "&fWhere it can open" : "&fStraight there").lore(wild
			? new String[] {"&7The copies open to you,", "&7and any you can open now."}
			: new String[] {"&7A tunnel follows what it is fed.", "&7Put in one piece of a copy's ore and it", "&7opens on that copy, if it is open to you."}));
		int pages = Math.max(1, (straight.size() + STRAIGHT.length - 1) / STRAIGHT.length);
		page = Math.floorMod(page, pages);
		for (int i = 0; i < STRAIGHT.length; i++) {
			int index = page * STRAIGHT.length + i;
			if (index >= straight.size()) {
				break;
			}
			Copy copy = straight.get(index);
			if (wild) {
				set(STRAIGHT[i], way(copy, "&f" + copy.title()), () -> onDown(copy));
				continue;
			}
			String follow = wakes.get(copy), ticket = Trips.ticket(player, copy);
			Icon icon = Icon.of(follow != null ? Items.ENDER_EYE : ticket != null ? Items.ENDER_PEARL : Items.FLINT).name("&f" + copy.title());
			if (follow != null) {
				icon.lore("&7" + follow + " just went through.", "", "&eClick to turn the doorway after them");
			} else if (ticket != null) {
				icon.lore("&7Takes one &f" + com.civilcraft.items.CustomItems.get(ticket).name() + "&7.", "", "&eClick to turn the doorway there");
			} else {
				icon.lore("&cYou carry none of its ore.", "&7Walk there, or bring some.");
			}
			set(STRAIGHT[i], icon, () -> {
				if (follow != null) {
					go(copy, null);
				} else if (ticket != null) {
					go(copy, ticket);
				}
			});
		}
		if (pages > 1) {
			set(49, Icon.of(Items.ARROW).name("&fMore").lore("&7Page " + (page + 1) + " of " + pages), () -> {
				page++;
				refresh();
			});
		}
	}

	/** Goes to a copy that is open, or opens it first for its price when everything else it needs is done. */
	private void onDown(Copy copy) {
		CopyAccess.State state = CopyAccess.state(player, copy);
		if (state == CopyAccess.State.READY) {
			String why = CopyAccess.dial(player, copy);
			if (why != null) {
				Txt.actionBar(player, "&c" + why);
				return;
			}
			Txt.send(player, "&a" + copy.title() + " is open to you.");
		}
		if (CopyLog.isOpen(player, copy) || Trips.wakesNear(player).containsKey(copy)) {
			go(copy, null);
		}
	}

	private Icon way(Copy copy, String label) {
		CopyAccess.State state = CopyAccess.state(player, copy);
		if (state == CopyAccess.State.OPEN) {
			return Icon.of(Items.ENDER_EYE).name(label).lore("&7To &f" + copy.title(), "&7Warp &f" + copy.warp() + "%", "&7Mobs near level &f" + copy.mobLevel(), "", "&eClick to turn the doorway there");
		}
		List<String> lore = new ArrayList<>(List.of("&7To &f" + copy.title()));
		if (state == CopyAccess.State.READY) {
			lore.add("&7It opens for:");
			lore.addAll(CopyAccess.price(copy).lines(player));
			lore.add("");
			lore.add(CopyAccess.price(copy).met(player) ? "&eClick to pay and turn it there" : "&cYou do not have all of it.");
			return Icon.of(Items.ENDER_PEARL).name(label).lore(lore.toArray(String[]::new));
		}
		lore.add("&cIt is not open to you.");
		CopyAccess.needs(player, copy).forEach(need -> lore.add((need.met() ? "&a" : "&c") + need.text()));
		return Icon.gui("locked").name(label).lore(lore.toArray(String[]::new));
	}

	private boolean near() {
		return at.closerToCenterThan(player.position(), REACH);
	}

	private void go(Copy copy, @Nullable String ticket) {
		player.closeContainer();
		if (!near()) {
			return;
		}
		if (ticket != null && !player.isCreative() && (!CopyLog.isOpen(player, copy) || !new Cost().with(ticket, 1).take(player))) {
			Txt.actionBar(player, "&cThe tunnel did not take it.");
			return;
		}
		Gates.dial(gate, copy);
		Txt.actionBar(player, copy.tint() + "The doorway opens on " + copy.title() + ". &7Walk through.");
	}
}
