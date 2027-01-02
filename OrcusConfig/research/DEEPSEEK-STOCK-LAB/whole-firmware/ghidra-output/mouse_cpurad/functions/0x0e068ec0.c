
int FUN_0e068ec0(char *param_1,uint param_2)

{
  undefined2 uVar1;
  bool bVar2;
  int iVar3;
  uint uVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  undefined4 *puVar7;
  int iVar8;
  char *pcVar9;
  uint uVar10;
  uint uVar11;
  undefined4 uVar12;
  undefined4 local_4c;
  byte local_48;
  undefined1 local_47 [19];
  char local_34 [4];
  undefined4 uStack_30;
  ushort auStack_2a [7];
  char acStack_1c [8];
  
  local_4c = 0;
  FUN_0e08864a(&local_48,0,0x14);
  if (param_1 == (char *)0x0) {
    return 0;
  }
  if (param_2 < 3) {
    return 0;
  }
  uVar11 = (uint)(byte)(*param_1 - 1);
  if (2 < uVar11) {
    return 0;
  }
  local_4c = CONCAT22(local_4c._2_2_,*(undefined2 *)(param_1 + 1));
  if (param_1[2] == '\x01') {
    if (param_2 < 5) {
      return 0;
    }
    local_4c = CONCAT13((char)*(undefined2 *)(param_1 + 3),
                        CONCAT12((char)((ushort)*(undefined2 *)(param_1 + 3) >> 8),
                                 *(undefined2 *)(param_1 + 1)));
    local_48 = 5;
  }
  else {
    if (param_1[2] != '\0') {
      return 0;
    }
    if (param_2 == 3) {
      return 0;
    }
    local_48 = param_1[3];
    uVar4 = (uint)local_48;
    if (4 < uVar4 - 1) {
      return 0;
    }
    if (param_2 < (uVar4 + 1) * 4) {
      return 0;
    }
    puVar7 = &local_4c;
    uVar10 = 0;
    do {
      uVar1 = *(undefined2 *)(param_1 + 4);
      uVar10 = uVar10 + 1;
      *(char *)((int)puVar7 + 5) = (char)((ushort)uVar1 >> 8);
      *(char *)((int)puVar7 + 6) = (char)uVar1;
      uVar1 = *(undefined2 *)(param_1 + 6);
      *(char *)((int)puVar7 + 7) = (char)((ushort)uVar1 >> 8);
      *(char *)(puVar7 + 2) = (char)uVar1;
      puVar7 = puVar7 + 1;
      param_1 = param_1 + 4;
    } while (uVar10 < uVar4);
  }
  iVar3 = FUN_0e080268(local_34,&local_4c);
  if (iVar3 != 0) {
    uVar4 = FUN_0e068ab0(uVar11,0);
    iVar8 = 0;
    while (auStack_2a[iVar8 * 2] <= uVar4) {
      iVar8 = iVar8 + 1;
      if (iVar8 == 5) {
        uVar12 = 0;
        bVar2 = (bool)isCurrentModePrivileged();
        if (bVar2) {
          uVar12 = getBasePriority();
        }
        bVar2 = (bool)isCurrentModePrivileged();
        if ((bVar2) && (uVar4 = getBasePriority(), uVar4 == 0 || 0x60 < uVar4)) {
          setBasePriority(0x60);
        }
        InstructionSynchronizationBarrier(0xf);
        pcVar9 = local_34;
        puVar7 = (undefined4 *)(uVar11 * 0x1c + DAT_0e068ff0);
        do {
          uVar5 = *(undefined4 *)pcVar9;
          uVar6 = *(undefined4 *)(pcVar9 + 4);
          pcVar9 = pcVar9 + 8;
          *puVar7 = uVar5;
          puVar7[1] = uVar6;
          puVar7 = puVar7 + 2;
        } while (pcVar9 != acStack_1c);
        *puVar7 = *(undefined4 *)pcVar9;
        *(int *)(DAT_0e068ff4 + uVar11 * 4) = *(int *)(DAT_0e068ff4 + uVar11 * 4) + 1;
        bVar2 = (bool)isCurrentModePrivileged();
        if (bVar2) {
          setBasePriority(uVar12);
        }
        InstructionSynchronizationBarrier(0xf);
        if (*(byte *)(DAT_0e068ff8 + 4) != uVar11) {
          return iVar3;
        }
        FUN_0e068c18();
        if (local_34[0] == '\0') {
          FUN_0e068a90();
          return iVar3;
        }
        return iVar3;
      }
    }
  }
  return 0;
}

