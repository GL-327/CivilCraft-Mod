package com.civilcraft.core.admin;

import com.civilcraft.economy.Coins;
import com.civilcraft.economy.Reason;
import com.civilcraft.items.CustomItems;
import com.civilcraft.skills.Skill;
import com.civilcraft.skills.Skills;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyWorlds;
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
import net.minecraft.server.permissions.LevelBasedPermissionSet;
import net.minecraft.server.permissions.PermissionSet;

/** What an admin leaves to somebody comes when they have done it, once and not before. */
public class InheritanceTest {
	private static final String HEIR = "test-heir";
	private static final String LEAVE = "cca inheritance " + HEIR + " ";

	@GameTest
	public void comesOnceAndNotBefore(GameTestHelper helper) {
		MinecraftServer server = helper.getLevel().getServer();
		ServerPlayer admin = player(helper, "test-testator", true);
		ServerPlayer heir = player(helper, HEIR, false);
		server.services().nameToIdCache().add(heir.nameAndId());

		helper.assertTrue(run(admin, LEAVE + "item diamond 70 skill_level mining 3") == 1, "The diamonds were not written down");
		expect(helper, heir, "minecraft:diamond", 0, "before the level");
		Skills.setLevel(heir, Skill.MINING, 3);
		expect(helper, heir, "minecraft:diamond", 70, "at the level");
		expect(helper, heir, "minecraft:diamond", 70, "a second later");

		// The first coin opens their purse, which comes with something in it.
		Coins.give(heir.getUUID(), 1, Reason.ADMIN, "test");
		long purse = Coins.purse(heir.getUUID());
		run(admin, LEAVE + "coins 1.5k coins_carried " + (purse + 1));
		Inheritance.look(heir);
		helper.assertTrue(Coins.purse(heir.getUUID()) == purse, "The coins came before they were due");
		run(admin, LEAVE + "coins 1 file_level 1");
		Inheritance.look(heir);
		Inheritance.look(heir);
		helper.assertTrue(Coins.purse(heir.getUUID()) == purse + 1501, "They carry " + Coins.purse(heir.getUUID()) + " and not " + (purse + 1501));

		String ours = CustomItems.all().iterator().next().id();
		Copy copy = Copies.byLabel("A1");
		run(admin, LEAVE + "item " + ours + " 1 in_copy a1");
		run(admin, LEAVE + "item civilcraft:" + ours + " 1 in_copy any");
		expect(helper, heir, ours, 0, "outside the copy");
		heir.setServerLevel(CopyWorlds.level(copy));
		expect(helper, heir, ours, 2, "inside the copy");
		heir.setServerLevel(helper.getLevel());

		helper.assertTrue(run(admin, LEAVE) == 0, "Something is still on the list");
		run(admin, LEAVE + "coins 5 next_join");
		run(admin, LEAVE + "coins 5 keeper_beaten any");
		helper.assertTrue(run(admin, LEAVE) == 2, "Two should be waiting and " + run(admin, LEAVE) + " are");
		Inheritance.look(heir);
		helper.assertTrue(run(admin, LEAVE) == 2, "One came although nothing was done for it");
		int last = Inheritance.last();
		helper.assertTrue(run(admin, LEAVE + "remove " + last) == 1 && run(admin, LEAVE + "remove " + (last - 1)) == 1, "They could not be taken back");
		helper.assertTrue(run(admin, LEAVE) == 0, "They are on the list although they were taken back");

		for (String wrong : new String[] {"item nosuchthing 1 file_level 1", "item air 1 file_level 1", "coins 0 file_level 1", "coins 5 in_copy z99", "coins 5 skill_level juggling 1",
			"coins 5 research nosuchthing"}) {
			helper.assertTrue(run(admin, LEAVE + wrong) < 0, "This was taken: " + wrong);
		}
		helper.assertTrue(run(heir, LEAVE + "coins 1m file_level 1") < 0, "Somebody who is no admin left themselves a million");
		helper.assertTrue(run(admin, LEAVE) == 0, "A wrong one is on the list");
		helper.succeed();
	}

	/** What the command gives back, or -1 when it was refused. */
	private static int run(ServerPlayer player, String command) {
		int[] back = {-1};
		player.level().getServer().getCommands().performPrefixedCommand(player.createCommandSourceStack().withCallback((worked, result) -> back[0] = worked ? result : -1), command.trim());
		return back[0];
	}

	private static void expect(GameTestHelper helper, ServerPlayer heir, String id, int count, String when) {
		Inheritance.look(heir);
		int has = 0;
		for (int slot = 0; slot < heir.getInventory().getContainerSize(); slot++) {
			if (id.equals(CustomItems.idOf(heir.getInventory().getItem(slot)))) {
				has += heir.getInventory().getItem(slot).getCount();
			}
		}
		helper.assertTrue(has == count, "They have " + has + " of " + id + " " + when + " and not " + count);
	}

	private static ServerPlayer player(GameTestHelper helper, String name, boolean admin) {
		MinecraftServer server = helper.getLevel().getServer();
		CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), name), false);
		ServerPlayer player = new ServerPlayer(server, helper.getLevel(), cookie.gameProfile(), cookie.clientInformation()) {
			@Override
			public PermissionSet permissions() {
				return admin ? LevelBasedPermissionSet.OWNER : super.permissions();
			}
		};
		Connection connection = new Connection(PacketFlow.SERVERBOUND);
		new EmbeddedChannel(connection);
		new ServerGamePacketListenerImpl(server, connection, player, cookie);
		return player;
	}
}
