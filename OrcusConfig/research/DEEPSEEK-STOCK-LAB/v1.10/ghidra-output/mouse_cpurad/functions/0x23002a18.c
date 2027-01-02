
undefined4 FUN_23002a18(undefined4 param_1,undefined1 *param_2,uint param_3)

{
  undefined1 uVar1;
  bool bVar2;
  undefined1 *puVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  undefined4 *puVar8;
  int iVar9;
  undefined4 uVar10;
  uint uVar11;
  byte *pbVar12;
  byte bVar13;
  uint uVar14;
  ushort uVar15;
  uint uVar16;
  byte local_38;
  undefined1 uStack_37;
  undefined1 uStack_36;
  undefined1 uStack_35;
  short sStack_34;
  undefined1 uStack_32;
  undefined1 uStack_31;
  undefined1 uStack_30;
  undefined1 local_2f;
  char local_2a;
  undefined4 uStack_28;
  
  puVar3 = DAT_23002c50;
  pbVar12 = &local_38;
  switch(param_1) {
  case 2:
    *DAT_23002c50 = *param_2;
    iVar4 = thunk_FUN_0e06ea98(1);
    if (iVar4 == 0) {
      return 1;
    }
    thunk_FUN_0e0886b6(&uStack_37,0,0xf);
    local_38 = 3;
    uStack_36 = *puVar3;
    local_2a = 10;
    uVar10 = thunk_FUN_0e06e9d0(1,&local_38,0x10);
    return uVar10;
  case 3:
    thunk_FUN_0e0886b6(&uStack_37,0,0xf);
    puVar3 = DAT_23002c50;
    local_38 = 3;
    uVar10 = *(undefined4 *)(param_2 + 1);
    uStack_35 = (undefined1)uVar10;
    sStack_34 = (short)((uint)uVar10 >> 8);
    uStack_32 = (undefined1)((uint)uVar10 >> 0x18);
    uStack_31 = (undefined1)*(undefined2 *)(param_2 + 5);
    uStack_30 = (undefined1)((ushort)*(undefined2 *)(param_2 + 5) >> 8);
    local_2f = param_2[7];
    uStack_36 = *DAT_23002c50;
    local_2a = 10;
    iVar5 = thunk_FUN_0e06e9d0(1,&local_38,0x10);
    iVar4 = DAT_23002c54;
    if (iVar5 != 0) {
      return 1;
    }
    uVar10 = 0;
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      uVar10 = getBasePriority();
    }
    bVar2 = (bool)isCurrentModePrivileged();
    if ((bVar2) && (uVar14 = getBasePriority(), uVar14 == 0 || 0x60 < uVar14)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    uVar14 = (uint)*(byte *)(DAT_23002c54 + 0x282);
    if (*(char *)(DAT_23002c54 + 0x281) == '\0') {
      if (uVar14 == 0) {
        uVar14 = (uint)*(byte *)(DAT_23002c54 + 0x284);
      }
      iVar5 = (short)((short)uVar14 - 1U & 0xff) * 0x19 + 0x28e;
      iVar4 = DAT_23002c54 + iVar5;
      if ((*(byte *)(DAT_23002c54 + iVar5) & 0x3f) != 3) {
        bVar2 = (bool)isCurrentModePrivileged();
        if (bVar2) {
          setBasePriority(uVar10);
        }
        InstructionSynchronizationBarrier(0xf);
        return 0;
      }
      iVar5 = (int)*(short *)(iVar4 + 6) + (int)CONCAT11(uStack_31,uStack_32);
      if (iVar5 < DAT_23002c58) {
        iVar5 = DAT_23002c58;
      }
      iVar9 = (int)*(short *)(iVar4 + 4) + (int)sStack_34;
      if (0x7ffe < iVar5) {
        iVar5 = 0x7fff;
      }
      if (iVar9 < DAT_23002c58) {
        iVar9 = DAT_23002c58;
      }
      if (0x7ffe < iVar9) {
        iVar9 = 0x7fff;
      }
      *(short *)(iVar4 + 6) = (short)iVar5;
      uVar1 = *puVar3;
      *(short *)(iVar4 + 4) = (short)iVar9;
      *(undefined1 *)(iVar4 + 2) = uVar1;
    }
    else {
      puVar8 = (undefined4 *)(uVar14 * 0x19 + DAT_23002c54 + 0x28e);
      do {
        uVar6 = *(undefined4 *)pbVar12;
        uVar7 = *(undefined4 *)((int)pbVar12 + 4);
        pbVar12 = (byte *)((int)pbVar12 + 8);
        *puVar8 = uVar6;
        puVar8[1] = uVar7;
        puVar8 = puVar8 + 2;
      } while (pbVar12 != (byte *)&uStack_28);
      *(undefined1 *)(uVar14 * 0x19 + iVar4 + 0x28c) = 0x10;
      uVar14 = uVar14 + 1 & 0xff;
      if (*(byte *)(iVar4 + 0x284) <= uVar14) {
        uVar14 = 0;
      }
      *(char *)(iVar4 + 0x282) = (char)uVar14;
      if (*(byte *)(iVar4 + 0x283) == uVar14) {
        *(undefined1 *)(iVar4 + 0x280) = 1;
      }
      *(undefined1 *)(iVar4 + 0x281) = 0;
    }
    bVar2 = (bool)isCurrentModePrivileged();
    if (bVar2) {
      setBasePriority(uVar10);
    }
    InstructionSynchronizationBarrier(0xf);
    return 1;
  default:
    return 0;
  case 6:
    uVar14 = 8;
    bVar13 = 5;
    break;
  case 7:
    uVar14 = 8;
    bVar13 = 4;
    break;
  case 8:
    uVar14 = 0xc;
    bVar13 = 1;
    break;
  case 9:
    uVar14 = 8;
    bVar13 = 6;
    break;
  case 10:
    uVar14 = 0xc;
    bVar13 = 7;
  }
  uVar15 = 0;
  uVar11 = ((param_3 + uVar14) - 1) / uVar14 - 1 & 0xffff;
  while( true ) {
    thunk_FUN_0e0886b6(&uStack_37,0,0xf);
    if (uVar11 == uVar15) {
      thunk_FUN_0e088668(&uStack_36,param_2,param_3);
      local_38 = bVar13 | 0x80;
      uVar16 = param_3;
    }
    else {
      local_38 = bVar13;
      thunk_FUN_0e088668(&uStack_36,param_2,uVar14);
      uVar16 = uVar14;
    }
    local_2a = (char)uVar16 + '\x02';
    iVar4 = thunk_FUN_0e06e9d0(5,&local_38,0x10);
    if (iVar4 == 0) break;
    uVar15 = uVar15 + 1;
    param_2 = param_2 + uVar16;
    param_3 = param_3 - uVar16 & 0xffff;
    if (uVar11 < uVar15) {
      return 1;
    }
  }
  return 0;
}

