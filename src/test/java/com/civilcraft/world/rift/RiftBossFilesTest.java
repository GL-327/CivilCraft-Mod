package com.civilcraft.world.rift;

import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.mobs.boss.file.BossFiles;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** Every rift guardian, of every type and tier, has a file. */
class RiftBossFilesTest {
	@BeforeAll
	static void bootstrap() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
	}

	@Test
	void everyGuardianHasAFile() {
		List<String> missing = new ArrayList<>();
		for (RiftType type : RiftType.values()) {
			for (RiftTier tier : RiftTier.ALL) {
				String id = RiftMobs.guardian(type, tier.number()).id();
				if (BossFiles.get(id) == null) {
					missing.add(id);
				}
			}
		}
		assertTrue(missing.isEmpty(), "no boss file for " + missing);
	}
}
