package com.civilcraft.skills;

import com.civilcraft.core.player.Profile;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.economy.Coins;
import com.civilcraft.economy.Reason;
import java.util.UUID;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;

/** The skill XP rebase for somebody whose purse is all but full: what does not fit stays owed and is paid once, when there is room. */
public class XpRebaseOwedTest {
	private static final long ROOM = 1_000;

	@GameTest
	public void aFullPurseIsPaidLater(GameTestHelper helper) {
		UUID id = UUID.randomUUID();
		Profile profile = Profiles.of(id);
		SkillData data = profile.get(Skills.DATA);
		data.xp.put(Skill.MINING.id, 5_000_000d);
		data.rebases.remove(XpRebase.ID);
		data.invalidate();
		// The first coin opens the account, which puts the starting purse in it.
		Coins.give(id, 1, Reason.ADMIN, "test");
		Coins.give(id, Coins.room(id) - ROOM, Reason.ADMIN, "test");
		try {
			XpRebase.onLoad(profile);
			long owed = data.owed;
			helper.assertTrue(data.rebases.contains(XpRebase.ID) && data.xp.get(Skill.MINING.id) < 5_000_000d, "The rebase did not run");
			helper.assertTrue(Coins.purse(id) == Coins.MAX_BALANCE, "The purse should be filled to the brim, it holds " + Coins.purse(id));
			helper.assertTrue(owed > 0 && (owed + ROOM) % XpRebase.COINS_PER_LEVEL == 0, "Paid and owed should add up to whole levels, owed " + owed);
			helper.assertTrue(data.notice != null && data.notice.contains("did not fit in your purse"), "The notice says nothing of the rest: " + data.notice);

			XpRebase.onLoad(profile);
			helper.assertTrue(data.owed == owed && Coins.purse(id) == Coins.MAX_BALANCE, "A full purse was paid again");

			Coins.take(id, 400, Reason.ADMIN, "test");
			XpRebase.onLoad(profile);
			helper.assertTrue(data.owed == owed - 400 && Coins.purse(id) == Coins.MAX_BALANCE, "Room for 400 should pay 400, owed " + data.owed);

			Coins.take(id, owed + 5_000, Reason.ADMIN, "test");
			long before = Coins.purse(id);
			XpRebase.onLoad(profile);
			helper.assertTrue(data.owed == 0 && Coins.purse(id) == before + owed - 400, "The rest was not paid in full, owed " + data.owed);
			XpRebase.onLoad(profile);
			helper.assertTrue(Coins.purse(id) == before + owed - 400, "The rest was paid twice");
		} finally {
			Coins.take(id, Coins.purse(id), Reason.ADMIN, "test");
		}
		helper.succeed();
	}
}
