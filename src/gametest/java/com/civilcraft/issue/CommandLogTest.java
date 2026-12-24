package com.civilcraft.issue;

import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.List;
import java.util.UUID;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.network.protocol.game.ServerboundChatCommandPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;

/** An {@code /issue} report carries the last ten commands a player typed, and never a private message. */
public class CommandLogTest {
	@GameTest
	public void theLastTenCommandsAreKeptAndPrivateTalkIsNot(GameTestHelper helper) {
		ServerPlayer player = player(helper);
		ServerGamePacketListenerImpl listener = listener(helper, player);
		UUID id = player.getUUID();
		for (int i = 1; i <= 12; i++) {
			CommandLog.typed(player, "cca copy go " + i);
		}
		List<String> kept = CommandLog.recent(id);
		helper.assertTrue(kept.size() == 10, "Kept " + kept.size() + " commands, not 10");
		helper.assertTrue(kept.get(0).equals("/cca copy go 3") && kept.get(9).equals("/cca copy go 12"), "The kept commands are " + kept);

		for (String talk : List.of("msg Steve secret plan", "tell Steve hi", "w Steve hi", "r on my way", "minecraft:msg Steve hi",
			"execute as @a run msg Steve secret", "issue the shop is cut off", "teammsg behind you", "hunter2")) {
			CommandLog.typed(player, talk);
		}
		helper.assertTrue(CommandLog.recent(id).equals(kept), "Private talk was kept: " + CommandLog.recent(id));

		// The same goes through the packet a client sends, which is where the typing is seen.
		listener.handleChatCommand(new ServerboundChatCommandPacket("msg Steve secret plan"));
		helper.assertTrue(CommandLog.recent(id).equals(kept), "A typed private message was kept: " + CommandLog.recent(id));
		listener.handleChatCommand(new ServerboundChatCommandPacket("help"));
		helper.assertTrue("/help".equals(CommandLog.recent(id).getLast()), "A typed command was not kept: " + CommandLog.recent(id));

		CommandLog.forget(id);
		helper.assertTrue(CommandLog.recent(id).isEmpty(), "The commands were kept after the player left");
		helper.succeed();
	}

	private static ServerGamePacketListenerImpl listener(GameTestHelper helper, ServerPlayer player) {
		MinecraftServer server = helper.getLevel().getServer();
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		new EmbeddedChannel(connection);
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(player.getGameProfile(), false);
		return new ServerGamePacketListenerImpl(server, connection, player, cookie);
	}

	private static ServerPlayer player(GameTestHelper helper) {
		MinecraftServer server = helper.getLevel().getServer();
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "test-commands"), false);
		return new ServerPlayer(server, helper.getLevel(), cookie.gameProfile(), cookie.clientInformation());
	}
}
