package com.civilcraft.faction;

import com.civilcraft.automation.Minions;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.PagedMenu;
import com.civilcraft.core.text.Txt;
import eu.pb4.sgui.api.ClickType;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Items;

/** Every member's minions, with a way to collect from all of them. What they make goes to whoever collects. */
final class MinionsMenu extends PagedMenu<Minions.Placed> {
	private MinionsMenu(ServerPlayer player) {
		super(player, "&8Faction minions");
	}

	static void open(ServerPlayer player) {
		if (Factions.shut(player)) {
			return;
		}
		if (Factions.of(player.getUUID()) == null) {
			Txt.send(player, "&cYou are not in a faction.");
			return;
		}
		new MinionsMenu(player).open();
	}

	@Override
	protected List<Minions.Placed> entries() {
		List<Minions.Placed> all = new ArrayList<>();
		for (UUID member : Factions.members(player.getUUID())) {
			all.addAll(Minions.ownedBy(member));
		}
		return all;
	}

	@Override
	protected String emptyText() {
		return "&7Nobody in the faction has placed a minion";
	}

	@Override
	protected Icon icon(Minions.Placed placed) {
		Minions.catchUp(placed, System.currentTimeMillis());
		return Icon.of(Minions.iconOf(placed)).name("&a" + Minions.title(placed)).lore(
			"&7Owner &f" + Factions.nameOf(placed.owner),
			"&7Stored &f" + Minions.storedCount(placed) + " &8| &7banked XP &b" + Txt.num(Math.round(placed.bankedXp)),
			"", "&aClick to collect");
	}

	@Override
	protected void clicked(Minions.Placed placed, ClickType click) {
		Minions.collect(player, placed);
		refresh();
	}

	@Override
	protected void draw() {
		super.draw();
		set(4, Icon.of(Items.HOPPER).name("&aCollect all").lore("&7From every minion listed here.", "&7It all comes to you."), () -> {
			entries().forEach(placed -> Minions.collect(player, placed));
			refresh();
		});
	}
}
