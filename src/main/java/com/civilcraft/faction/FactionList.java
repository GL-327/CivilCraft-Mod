package com.civilcraft.faction;

import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.PagedMenu;
import com.civilcraft.core.text.Txt;
import com.civilcraft.settlement.Settlement;
import eu.pb4.sgui.api.ClickType;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.DyeColor;

/** Every faction on the server, who is in each, whether it has room and a way to ask to join. */
final class FactionList extends PagedMenu<Faction> {
	private FactionList(ServerPlayer player) {
		super(player, "&8Factions");
	}

	static void open(ServerPlayer player) {
		if (Factions.shut(player)) {
			return;
		}
		new FactionList(player).open();
	}

	@Override
	protected boolean searchable() {
		return true;
	}

	@Override
	protected String searchText(Faction faction) {
		return faction.name;
	}

	@Override
	protected List<Faction> entries() {
		return Factions.all().stream().sorted(Comparator.comparing((Faction faction) -> -faction.members.size()).thenComparing(faction -> faction.name)).toList();
	}

	@Override
	protected Icon icon(Faction faction) {
		List<String> lines = new ArrayList<>();
		String closed = Factions.closed(faction);
		lines.add(closed == null ? "&aHas room &8| &7" + faction.members.size() + "/" + Factions.capacity(faction) : "&cNo room &8| &7" + faction.members.size() + "/" + Factions.capacity(faction));
		lines.add("&7Average file level &f" + Math.round(Factions.average(faction)));
		Settlement settlement = Factions.settlement(faction);
		if (settlement != null) {
			lines.add("&7Holds &f" + settlement.name + " &8(" + settlement.tierInfo().name() + ")");
		}
		lines.add("");
		for (UUID id : faction.members) {
			lines.add((id.equals(faction.leader) ? "&e" : "&f") + Factions.nameOf(id));
		}
		lines.add("");
		if (Factions.of(player.getUUID()) != null) {
			lines.add(Factions.of(player.getUUID()) == faction ? "&7Your faction" : "&8You are in a faction already");
		} else if (closed != null) {
			lines.add("&8" + closed);
		} else {
			lines.add("&7Needs " + FactionRules.needed(faction.members.size()) + " of " + faction.members.size() + " to say yes");
			lines.add("&eClick to ask to join");
		}
		return Icon.of(net.minecraft.world.item.Items.BANNER.pick(DyeColor.byName(faction.color, DyeColor.WHITE))).name(Factions.code(faction) + Factions.label(faction)).lore(lines);
	}

	@Override
	protected void clicked(Faction faction, ClickType click) {
		if (Factions.of(player.getUUID()) != null) {
			Txt.send(player, "&cYou are in a faction already.");
			return;
		}
		Factions.request(player, faction);
		refresh();
	}
}
