
undefined4 FUN_0e0b8a68(int param_1,uint param_2,uint param_3)

{
  code *pcVar1;
  byte bVar2;
  uint uVar3;
  int iVar4;
  int iVar5;
  undefined4 *puVar6;
  uint uVar7;
  int iVar8;
  uint uVar9;
  bool bVar10;
  undefined1 local_36;
  undefined1 local_35;
  undefined4 local_34;
  undefined4 uStack_30;
  undefined4 local_2c;
  undefined4 *local_28;
  undefined4 *puStack_24;
  
  iVar8 = *(int *)(param_1 + 4);
  uVar3 = param_3 << 0x1b;
  bVar10 = (int)uVar3 < 0;
  if (bVar10) {
    uVar3 = 3;
  }
  bVar2 = *(byte *)(iVar8 + 0xc);
  uVar7 = param_3 & 0x306;
  if (!bVar10) {
    uVar3 = (param_3 & 0x3f) >> 5;
  }
  uVar9 = param_2 & 0x1f | (uint)bVar2 << 5;
  local_35 = (undefined1)uVar3;
  if (uVar7 == 0x106) {
    uVar7 = 9;
  }
  else if (uVar7 < 0x107) {
    if (uVar7 == 6) {
      uVar7 = 8;
    }
    else if (uVar7 < 7) {
      if ((uVar7 != 0) && (uVar7 != 2)) {
        return 0xffffffea;
      }
    }
    else {
      if (uVar7 != 0x100) {
        return 0xffffffea;
      }
      uVar7 = 1;
    }
  }
  else if (uVar7 == 0x202) {
    uVar7 = 6;
  }
  else if (uVar7 == 0x300) {
    uVar7 = 5;
  }
  else {
    if (uVar7 != 0x200) {
      return 0xffffffea;
    }
    uVar7 = 4;
  }
  iVar5 = param_3 << 0xc;
  if (iVar5 < 0) {
    *(int *)(*(int *)(iVar8 + 4) + 4) = 1 << (param_2 & 0xff);
  }
  else {
    iVar4 = param_3 << 0xd;
    bVar10 = iVar4 < 0;
    if (bVar10) {
      iVar5 = *(int *)(iVar8 + 4);
      iVar4 = 1 << (param_2 & 0xff);
    }
    if (bVar10) {
      *(int *)(iVar5 + 8) = iVar4;
    }
  }
  if (*(int *)(iVar8 + 0x10) == 0) {
    if (0x13f < uVar9) {
                    /* WARNING: Does not return */
      pcVar1 = (code *)software_udf(0xff,0xe0b8be6);
      (*pcVar1)();
    }
    iVar8 = *(int *)(DAT_0e0b8be8 + (uint)bVar2 * 4) + (param_2 & 0x1f) * 4;
    *(uint *)(iVar8 + 0x80) =
         (param_3 & 0x3ffff) >> 0x11 | (((param_3 ^ 0x10000) & 0x1ffff) >> 0x10) << 1 |
         *(uint *)(iVar8 + 0x80) & 0xfffff0f0 | uVar3 << 2 | uVar7 << 8;
  }
  else {
    iVar8 = iVar8 + 0x10;
    iVar5 = FUN_0e0b9bf8(iVar8,uVar9,&local_36);
    if ((param_3 & 0x30000) == 0) {
      thunk_FUN_0e0b9838(iVar8,uVar9);
    }
    else {
      local_28 = &local_34;
      puStack_24 = (undefined4 *)0x0;
      local_34 = 0;
      uStack_30 = 0;
      local_2c = (undefined1 *)0x0;
      iVar4 = FUN_0e0b98dc(iVar8,uVar9,&local_2c);
      if (iVar4 != DAT_0e0b8bec) {
        return 0xffffffea;
      }
      puVar6 = (undefined4 *)(param_3 & 0x20000);
      if (puVar6 == (undefined4 *)0x0) {
        local_2c = &local_35;
        local_28 = puVar6;
        puStack_24 = puVar6;
        iVar4 = FUN_0e0b98dc(iVar8,uVar9,&local_2c);
      }
      else {
        local_2c = (undefined1 *)
                   ((CONCAT22(CONCAT11(local_2c._3_1_,local_35),
                              CONCAT11((char)(param_3 >> 0x10),(char)uVar7)) ^ 0x100) & 0xffff01ff);
        iVar4 = FUN_0e0b9ab4(iVar8,uVar9,&local_2c,0);
      }
      if (iVar4 != DAT_0e0b8bec) {
        return 0xffffffea;
      }
    }
    if (iVar5 == DAT_0e0b8bec) {
      FUN_0e0b9cf4(iVar8,local_36);
    }
  }
  return 0;
}

