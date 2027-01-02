
undefined4 FUN_0e06f574(uint param_1,uint param_2,int param_3,uint param_4)

{
  undefined2 uVar1;
  undefined4 *puVar2;
  int iVar3;
  undefined4 *puVar4;
  int iVar5;
  uint uVar6;
  int iVar7;
  undefined4 *puVar8;
  undefined4 *extraout_r3;
  uint uVar9;
  undefined4 *puVar10;
  int iVar11;
  uint uVar12;
  
  iVar3 = DAT_0e06f67c;
  if ((param_3 != 0) && (param_4 != 0)) {
    iVar11 = 0;
    uVar12 = param_4;
    do {
      puVar8 = DAT_0e06f680;
      iVar7 = iVar3 + iVar11 * 0x44;
      if (*(ushort *)(iVar7 + 0x19) == param_1) {
        iVar7 = *(int *)(iVar7 + 0x57);
        if (iVar7 == 0) {
          return 0;
        }
        if (param_2 < 0x800) {
          if (param_2 == 6) {
            iVar5 = iVar11 * 0x44 + 0x19;
            uVar1 = *(undefined2 *)(iVar5 + iVar3 + 4);
            *DAT_0e06f680 = *(undefined4 *)(iVar3 + iVar5);
            *(undefined2 *)(puVar8 + 1) = uVar1;
          }
          uVar6 = param_2;
        }
        else {
          uVar6 = param_2 & 0x7ff;
        }
        puVar10 = (undefined4 *)(uVar6 + param_4);
        puVar4 = (undefined4 *)(*(int *)(iVar11 * 0x44 + iVar3 + 0x1b) + 6);
        puVar2 = (undefined4 *)((int)puVar8 + uVar6);
        if ((puVar10 < puVar4) && (puVar10 < (undefined4 *)0x800)) {
          puVar8 = (undefined4 *)(param_4 + param_2);
          if (puVar8 < puVar4) {
            uVar6 = param_4;
            goto LAB_0e06f666;
          }
LAB_0e06f66e:
          FUN_0e088668(puVar2,param_3,param_4,puVar8,uVar12);
          uVar9 = (uint)puVar10 & 0xffff;
        }
        else {
          if (puVar10 < (undefined4 *)0x801) goto LAB_0e06f66e;
          FUN_0e088668(puVar2,param_3,param_4 - ((param_4 - 0x800) + uVar6 & 0xffff),puVar8,uVar12);
          uVar9 = 0x800;
        }
        iVar3 = (**(code **)(*(int *)(DAT_0e06f684 + 8) + 4))
                          (DAT_0e06f684,iVar7 + (param_2 & 0xfffff800),DAT_0e06f680,
                           uVar9 + 0xf & 0xfff0);
        if (iVar3 != 0) {
          return 0;
        }
        if (puVar10 < (undefined4 *)0x801) {
          return 1;
        }
        uVar6 = (param_4 - 0x800) + uVar6 & 0xffff;
        param_3 = (param_4 - uVar6) + param_3;
        puVar2 = DAT_0e06f680;
        puVar8 = extraout_r3;
LAB_0e06f666:
        FUN_0e088668(puVar2,param_3,uVar6,puVar8,uVar12);
        return 1;
      }
      iVar11 = iVar11 + 1;
      FUN_0e06e704();
    } while (iVar11 != 0x14);
  }
  return 0;
}

