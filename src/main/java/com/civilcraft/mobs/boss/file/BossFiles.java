package com.civilcraft.mobs.boss.file;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.jspecify.annotations.Nullable;

/** Every boss file, by boss id. Copy keepers are keyed "copy:" and the copy's number, everything else by its creature id. */
public final class BossFiles {
	private static final Map<String, BossFile> BY_ID = new LinkedHashMap<>();

	static {
		for (List<BossFile> group : List.of(SlayerFiles.all(), WorldFiles.all(), CopyFilesA.all(), CopyFilesB.all(), CopyFilesC.all(), CopyFilesD.all(), CopyFilesE.all())) {
			for (BossFile file : group) {
				if (BY_ID.putIfAbsent(file.id(), file) != null) {
					throw new IllegalStateException("two boss files for " + file.id());
				}
			}
		}
	}

	private BossFiles() {
	}

	public static @Nullable BossFile get(String id) {
		return BY_ID.get(id);
	}

	public static Map<String, BossFile> all() {
		return Map.copyOf(BY_ID);
	}

	public static String copyId(String number) {
		return "copy:" + number;
	}
}
