package com.civilcraft.items.relic;

import com.civilcraft.core.Ids;
import com.civilcraft.items.CustomItems;
import com.civilcraft.stats.PlayerStats;
import com.civilcraft.stats.Stat;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.UUID;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.entity.ai.attributes.Attributes;

/** A charm that is taken out of the bag leaves every stat it gave, and its attribute modifier, where they were. */
public class RelicBagTest {
	private static final String CHARM = "wayfarers_compass";

	@GameTest
	public void takingACharmOutLeavesNoStatBehind(GameTestHelper helper) {
		ServerPlayer player = player(helper);
		PlayerStats.of(player);
		double speed = player.getAttribute(Attributes.MOVEMENT_SPEED).getValue();
		double[] before = new double[Stat.values().length];
		for (Stat stat : Stat.values()) {
			before[stat.ordinal()] = PlayerStats.get(player, stat);
		}

		player.getInventory().setItem(0, CustomItems.stack(CHARM, 1));
		helper.assertTrue(RelicBag.quickDeposit(player, 0), "The charm would not go into the bag");
		helper.assertTrue(Relics.has(player, CHARM), "The charm is not in the bag");
		helper.assertTrue(PlayerStats.get(player, Stat.SPEED) != before[Stat.SPEED.ordinal()], "The charm gives no speed while it is in the bag");

		RelicBag.takeOut(player, 0);
		helper.assertTrue(!Relics.has(player, CHARM), "The charm is still in the bag");
		// The periodic refresh recounts the stats of everyone online. This player is not in the list, so the same count is made here.
		PlayerStats.of(player);
		for (Stat stat : Stat.values()) {
			double now = PlayerStats.get(player, stat);
			helper.assertTrue(Math.abs(now - before[stat.ordinal()]) < 1e-6, stat + " is " + now + " after the charm came out, it was " + before[stat.ordinal()]);
		}
		helper.assertTrue(player.getAttribute(Attributes.MOVEMENT_SPEED).getValue() == speed, "The movement speed did not come back");
		helper.assertTrue(player.getAttribute(Attributes.MOVEMENT_SPEED).getModifier(Ids.of("stat_speed")) == null, "The speed modifier is still on the player");
		boolean back = false;
		for (int slot = 0; slot < player.getInventory().getContainerSize(); slot++) {
			back |= CHARM.equals(CustomItems.idOf(player.getInventory().getItem(slot)));
		}
		helper.assertTrue(back, "The charm did not come back to the inventory");
		helper.succeed();
	}

	private static ServerPlayer player(GameTestHelper helper) {
		MinecraftServer server = helper.getLevel().getServer();
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "test-relic"), false);
		ServerPlayer player = new ServerPlayer(server, helper.getLevel(), cookie.gameProfile(), cookie.clientInformation());
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		new EmbeddedChannel(connection);
		new ServerGamePacketListenerImpl(server, connection, player, cookie);
		return player;
	}
}
