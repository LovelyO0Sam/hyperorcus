
undefined4 FUN_0e0b6ffc(int param_1,uint param_2)

{
  ushort uVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  undefined4 extraout_r3;
  undefined4 uVar6;
  code *pcVar7;
  
  iVar3 = DAT_0e0b70a4;
  uVar5 = (uint)*(byte *)(param_2 + 1);
  iVar2 = *(int *)(param_1 + 0x10);
  if (uVar5 == 10) {
    uVar1 = *(ushort *)(param_2 + 2);
    iVar3 = *(int *)(iVar2 + 0x10);
    uVar5 = (uint)(uVar1 >> 8);
    uVar4 = uVar1 & 0xff;
    if ((uVar1 & 0xff) == 0) {
      *(char *)(iVar3 + 0x34) = (char)(uVar1 >> 8);
    }
    pcVar7 = *(code **)(*(int *)(iVar3 + 4) + 0xc);
    if (pcVar7 != (code *)0x0) {
      (*pcVar7)(iVar2,uVar4,uVar5 << 2,pcVar7,param_1,param_2);
      return 0;
    }
LAB_0e0b705e:
    iVar3 = FUN_0e0c292c(iVar2,uVar4,uVar5);
    *(undefined4 *)(DAT_0e0b70a4 + iVar3) = 0xffffff7a;
    return 0;
  }
  if (uVar5 == 0xb) {
    uVar4 = (uint)*(ushort *)(param_2 + 2);
    iVar3 = *(int *)(iVar2 + 0x10);
    uVar5 = *(uint *)(iVar3 + 4);
    if ((uVar4 < 2) && (*(char *)(**(int **)(iVar2 + 4) + 6) != '\0')) {
      if (*(byte *)(iVar3 + 0x35) == uVar4) {
        return 0;
      }
      *(char *)(iVar3 + 0x35) = (char)*(ushort *)(param_2 + 2);
      if (*(code **)(uVar5 + 0x14) == (code *)0x0) {
        return 0;
      }
      (**(code **)(uVar5 + 0x14))();
      return 0;
    }
    goto LAB_0e0b705e;
  }
  uVar4 = param_2;
  if (uVar5 == 9) {
    uVar4 = (uint)(*(ushort *)(param_2 + 2) >> 8);
    pcVar7 = *(code **)(*(int *)(*(int *)(iVar2 + 0x10) + 4) + 8);
    uVar5 = (uint)(byte)*(ushort *)(param_2 + 2);
    if (pcVar7 == (code *)0x0) goto LAB_0e0b705e;
    if (((uVar4 == 2) || (uVar4 == 3)) || (uVar4 == 1)) {
      (*pcVar7)();
      iVar2 = FUN_0e0c292c();
      uVar6 = extraout_r3;
      goto LAB_0e0b703a;
    }
  }
  iVar2 = FUN_0e0c292c(iVar2,uVar4,uVar5);
  uVar6 = 0xffffff7a;
LAB_0e0b703a:
  *(undefined4 *)(iVar3 + iVar2) = uVar6;
  return 0;
}

