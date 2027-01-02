
int FUN_0e0797dc(int param_1,uint param_2,uint param_3,byte param_4)

{
  code *pcVar1;
  byte bVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  undefined4 *puVar6;
  uint uVar7;
  int iVar8;
  uint uVar9;
  bool bVar10;
  undefined1 local_3e;
  byte local_3d;
  undefined4 local_3c;
  undefined4 uStack_38;
  undefined4 local_34;
  undefined4 *local_30;
  undefined4 *puStack_2c;
  
  bVar10 = (int)(param_3 << 0x1b) < 0;
  local_3d = param_4;
  if (bVar10) {
    local_3d = 3;
  }
  iVar8 = *(int *)(param_1 + 4);
  uVar9 = param_3 & 0x306;
  if (!bVar10) {
    local_3d = (byte)((param_3 & 0x3f) >> 5);
  }
  bVar2 = *(byte *)(iVar8 + 0xc);
  if (uVar9 == 0x106) {
    uVar9 = 9;
LAB_0e079858:
    iVar3 = FUN_0e07512c(param_1);
    if (iVar3 < 0) goto LAB_0e079828;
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
    uVar7 = param_2 & 0x1f | (uint)bVar2 << 5;
    if (*(int *)(iVar8 + 0x10) == 0) {
      if (0x13f < uVar7) {
                    /* WARNING: Does not return */
        pcVar1 = (code *)software_udf(0xff,0xe0799a2);
        (*pcVar1)();
      }
      iVar8 = *(int *)(DAT_0e0799a4 + (uint)bVar2 * 4) + (param_2 & 0x1f) * 4;
      *(uint *)(iVar8 + 0x80) =
           (param_3 & 0x3ffff) >> 0x11 | (((param_3 ^ 0x10000) & 0x1ffff) >> 0x10) << 1 |
           (uint)local_3d << 2 | *(uint *)(iVar8 + 0x80) & 0xfffff0f0 | uVar9 << 8;
    }
    else {
      iVar8 = iVar8 + 0x10;
      iVar5 = FUN_0e07adb4(iVar8,uVar7,&local_3e);
      if ((param_3 & 0x30000) != 0) {
        local_30 = &local_3c;
        puStack_2c = (undefined4 *)0x0;
        local_3c = 0;
        uStack_38 = 0;
        local_34 = (byte *)0x0;
        iVar4 = FUN_0e07aa98(iVar8,uVar7,&local_34);
        if (iVar4 == DAT_0e0799a8) {
          puVar6 = (undefined4 *)(param_3 & 0x20000);
          if (puVar6 == (undefined4 *)0x0) {
            local_34 = &local_3d;
            local_30 = puVar6;
            puStack_2c = puVar6;
            iVar4 = FUN_0e07aa98(iVar8,uVar7,&local_34);
          }
          else {
            local_34 = (byte *)((CONCAT22(CONCAT11(local_34._3_1_,local_3d),
                                          CONCAT11((char)(param_3 >> 0x10),(char)uVar9)) ^ 0x100) &
                               0xffff01ff);
            iVar4 = FUN_0e07ac70(iVar8,uVar7,&local_34,0);
          }
          if (iVar4 == DAT_0e0799a8) goto LAB_0e079918;
        }
        FUN_0e07501c(param_1);
        goto LAB_0e079824;
      }
      thunk_FUN_0e07a9f4(iVar8,uVar7);
LAB_0e079918:
      if (iVar5 == DAT_0e0799a8) {
        FUN_0e07aeb0(iVar8,local_3e);
      }
    }
    iVar8 = FUN_0e07501c(param_1);
    if (iVar3 == 0) {
      return iVar8;
    }
  }
  else {
    if (0x106 < uVar9) {
      if (uVar9 == 0x202) {
        uVar9 = 6;
      }
      else if (uVar9 == 0x300) {
        uVar9 = 5;
      }
      else {
        if (uVar9 != 0x200) goto LAB_0e079824;
        uVar9 = 4;
      }
      goto LAB_0e079858;
    }
    if (uVar9 == 6) {
      uVar9 = 8;
      goto LAB_0e079858;
    }
    if (uVar9 < 7) {
      if ((uVar9 == 0) || (uVar9 == 2)) goto LAB_0e079858;
    }
    else if (uVar9 == 0x100) {
      uVar9 = 1;
      goto LAB_0e079858;
    }
LAB_0e079824:
    iVar3 = -0x16;
  }
LAB_0e079828:
  return iVar3;
}

