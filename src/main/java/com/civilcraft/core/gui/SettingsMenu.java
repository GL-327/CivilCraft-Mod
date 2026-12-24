package com.civilcraft.core.gui;

import com.civilcraft.core.FreshLook;
import com.civilcraft.core.hud.Sidebar;
import com.civilcraft.mobs.NameplateMode;
import com.civilcraft.mobs.Nameplates;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.Commands;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Items;

/** Per player settings, opened from the hub or with {@code /cc settings}. */
public final class SettingsMenu extends Menu {
	private SettingsMenu(ServerPlayer player) {
		super(player, "&8Settings", 3);
	}

	public static void init() {
		MainMenu.add(90, Icon.of(Items.COMPARATOR).name("&6Settings").lore("&7Name plates, the sidebar and", "&7how the world looks"), SettingsMenu::open);
		CommandRegistrationCallback.EVENT.register((dispatcher, buildContext, selection) ->
			dispatcher.register(Commands.literal("cc").then(Commands.literal("settings").executes(context -> {
				open(context.getSource().getPlayerOrException());
				return 1;
			}))));
	}

	public static void open(ServerPlayer player) {
		new SettingsMenu(player).open();
	}

	@Override
	protected void draw() {
		NameplateMode mode = Nameplates.mode(player);
		boolean looks = FreshLook.offered(player);
		set(looks ? 10 : 11, Icon.of(Items.NAME_TAG).name("&eMob name plates: &f" + mode.label())
			.lore("&7How close a mob must be before", "&7you see its name, level and health", "&7Near: within 25 blocks", "&7Far: within 64 blocks", "&7It hides as soon as it is further", "", "&eClick to change"), () -> {
				Nameplates.cycle(player);
				refresh();
			});
		boolean research = Sidebar.showsResearch(player);
		set(looks ? 12 : 13, Icon.of(Items.BEACON).name("&eResearch on the sidebar: " + (research ? "&aOn" : "&cOff"))
			.lore("&7Shows your next research and how", "&7much of what it needs you have", "", "&eClick to toggle"), () -> {
				Sidebar.toggleResearch(player);
				refresh();
			});
		boolean on = Sidebar.enabled(player);
		set(looks ? 14 : 15, Icon.of(Items.LEVER).name("&eSidebar: " + (on ? "&aOn" : "&cOff"))
			.lore("&7The info board on the right", "", "&eClick to toggle"), () -> {
				Sidebar.toggle(player);
				refresh();
			});
		if (looks) {
			boolean worn = FreshLook.wears(player);
			set(16, Icon.of(worn ? Items.IRON_PICKAXE : Items.STICK).name("&e3D items: " + (worn ? "&aOn" : "&cOff"))
				.lore("&7The game's own tools, food and other", "&7things are solid in your hand. Off", "&7makes them flat again or leaves them", "&7to your own pack", "", "&7Your screen stops for a moment", "&7while the pictures change", "", "&eClick to toggle"), () -> {
					FreshLook.toggle(player);
					refresh();
				});
		}
	}
}
