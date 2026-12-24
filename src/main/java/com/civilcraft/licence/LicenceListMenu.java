package com.civilcraft.licence;

import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.PagedMenu;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.items.CustomItems;
import eu.pb4.sgui.api.ClickType;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** The per-item switches of Compacting and of Leave Behind. Everything starts off. */
final class LicenceListMenu extends PagedMenu<String> {
	private final boolean compacting;

	private LicenceListMenu(ServerPlayer player, boolean compacting) {
		super(player, compacting ? "&6Compacting" : "&6Leave Behind");
		this.compacting = compacting;
	}

	static void open(ServerPlayer player, boolean compacting) {
		new LicenceListMenu(player, compacting).open();
	}

	private Set<String> chosen() {
		LicenceData data = Licence.data(player);
		return compacting ? data.compact : data.leaveBehind;
	}

	@Override
	protected List<String> entries() {
		List<String> ids = new ArrayList<>(compacting ? LicenceMath.COMPACTABLE.keySet() : LicenceMath.LEAVE_BEHIND);
		if (compacting) {
			ids.removeIf(id -> !CustomItems.exists(LicenceMath.COMPACTABLE.get(id)));
		}
		ids.sort(null);
		return ids;
	}

	@Override
	protected Icon icon(String id) {
		Item item = BuiltInRegistries.ITEM.getOptional(Identifier.withDefaultNamespace(id)).orElse(Items.STONE);
		boolean on = chosen().contains(id);
		String name = new ItemStack(item).getHoverName().getString();
		Icon icon = Icon.of(item).name((on ? "&a" : "&c") + name + (on ? " &7on" : " &7off"))
			.lore(compacting ? "&7Packs into " + LicenceMath.COMPACTABLE.get(id).replace('_', ' ') + " at 160." : "&7Never picked up when you break it.", "&eClick to switch");
		return on ? icon.glint() : icon;
	}

	@Override
	protected void clicked(String id, ClickType click) {
		if (!chosen().remove(id)) {
			chosen().add(id);
		}
		Profiles.of(player).markDirty();
		refresh();
	}
}
