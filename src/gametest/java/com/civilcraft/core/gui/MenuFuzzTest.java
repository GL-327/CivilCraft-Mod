package com.civilcraft.core.gui;

import com.mojang.authlib.GameProfile;
import eu.pb4.sgui.api.ClickType;
import eu.pb4.sgui.api.SguiUtils;
import eu.pb4.sgui.api.gui.SimpleGui;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.component.DataComponents;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.inventory.ContainerInput;
import net.minecraft.world.item.ItemStack;

/**
 * Opens every menu a new player can reach and clicks every slot with every kind of click. A click may do anything a menu does,
 * but it may not throw, leave something on the cursor or put a menu icon into the player's hands. The player never joins.
 * Run with {@code gradlew runGameTest}.
 */
public class MenuFuzzTest {
	private static final List<String> MENUS = List.of("cc", "skills", "collections", "bestiary", "pets", "relics", "recipe", "customitems", "gov", "hunt",
		"bounty", "craft", "records", "stats", "level", "shop", "orders", "profile", "bank", "stocks", "party", "town", "vote", "caravan", "research",
		"bag", "backpack", "fish", "slayer", "minimap", "settings", "tutorial", "guide");

	private record Click(ClickType type, ContainerInput input) {
	}

	private static final List<Click> CLICKS = List.of(
		new Click(ClickType.MOUSE_LEFT, ContainerInput.PICKUP), new Click(ClickType.MOUSE_RIGHT, ContainerInput.PICKUP),
		new Click(ClickType.MOUSE_LEFT_SHIFT, ContainerInput.QUICK_MOVE), new Click(ClickType.MOUSE_RIGHT_SHIFT, ContainerInput.QUICK_MOVE),
		new Click(ClickType.NUM_KEY_1, ContainerInput.SWAP), new Click(ClickType.OFFHAND_SWAP, ContainerInput.SWAP),
		new Click(ClickType.DROP, ContainerInput.THROW), new Click(ClickType.CTRL_DROP, ContainerInput.THROW),
		new Click(ClickType.MOUSE_DOUBLE_CLICK, ContainerInput.PICKUP_ALL));

	@GameTest(maxTicks = 1200)
	public void everyMenuSurvivesEveryClick(GameTestHelper helper) {
		ServerPlayer player = player(helper);
		List<String> problems = new ArrayList<>();
		int[] opened = {0};
		for (int i = 0; i < MENUS.size(); i++) {
			String menu = MENUS.get(i);
			helper.runAfterDelay(i + 1L, () -> fuzz(player, menu, problems, opened));
		}
		helper.runAfterDelay(MENUS.size() + 2L, () -> {
			System.out.println("[menufuzz] " + opened[0] + " of " + MENUS.size() + " menus opened, " + problems.size() + " problems");
			problems.stream().limit(40).forEach(line -> System.out.println("[menufuzz] " + line));
			helper.assertTrue(opened[0] >= 15, "Only " + opened[0] + " menus opened for a new player");
			helper.assertTrue(problems.isEmpty(), problems.size() + " problems, the first: " + problems.stream().limit(5).toList());
			helper.succeed();
		});
	}

	private static void fuzz(ServerPlayer player, String command, List<String> problems, int[] opened) {
		MinecraftServer server = player.level().getServer();
		try {
			player.closeContainer();
			server.getCommands().performPrefixedCommand(player.createCommandSourceStack(), command);
		} catch (RuntimeException e) {
			problems.add("/" + command + " threw " + e);
			return;
		}
		if (!(SguiUtils.getCurrentGui(player) instanceof SimpleGui first)) {
			return;
		}
		opened[0]++;
		int size = first.getVirtualSize();
		for (Click click : CLICKS) {
			for (int slot = 0; slot < size; slot++) {
				try {
					if (!(SguiUtils.getCurrentGui(player) instanceof SimpleGui gui) || gui != first) {
						player.closeContainer();
						server.getCommands().performPrefixedCommand(player.createCommandSourceStack(), command);
						if (!(SguiUtils.getCurrentGui(player) instanceof SimpleGui again)) {
							break;
						}
						first = again;
						size = Math.min(size, first.getVirtualSize());
					}
					first.click(slot, click.type(), click.input());
					if (!player.containerMenu.getCarried().isEmpty()) {
						problems.add("/" + command + " slot " + slot + " " + click.type() + " left " + player.containerMenu.getCarried().getHoverName().getString() + " on the cursor");
						player.containerMenu.setCarried(ItemStack.EMPTY);
					}
				} catch (RuntimeException | AssertionError e) {
					problems.add("/" + command + " slot " + slot + " " + click.type() + " threw " + e);
					if (problems.size() > 200) {
						return;
					}
				}
			}
		}
		for (ItemStack stack : player.getInventory().getNonEquipmentItems()) {
			var lore = stack.get(DataComponents.LORE);
			if (lore != null && lore.lines().stream().anyMatch(line -> line.getString().contains("Click:") || line.getString().contains("Right click:") || line.getString().contains("Shift:"))) {
				problems.add("/" + command + " put a menu icon in the inventory: " + stack.getHoverName().getString());
			}
		}
		player.getInventory().clearContent();
	}

	private static ServerPlayer player(GameTestHelper helper) {
		MinecraftServer server = helper.getLevel().getServer();
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "menu-fuzz"), false);
		ServerPlayer player = new ServerPlayer(server, helper.getLevel(), cookie.gameProfile(), cookie.clientInformation());
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		new EmbeddedChannel(connection);
		new ServerGamePacketListenerImpl(server, connection, player, cookie);
		return player;
	}
}
