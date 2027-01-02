
void FUN_0e0696a0(int param_1,undefined1 *param_2,uint *param_3,int param_4)

{
  int iVar1;
  uint uVar2;
  ushort *puVar3;
  uint uVar4;
  uint uVar5;
  uint uVar6;
  ushort *puVar7;
  ushort *puVar8;
  uint uVar9;
  
  uVar6 = 0;
  puVar3 = (ushort *)(param_1 + -2);
  do {
    puVar3 = puVar3 + 1;
    uVar6 = uVar6 + *puVar3;
  } while (puVar3 != (ushort *)(param_1 + 0x1e));
  if (param_4 == 0) {
    puVar3 = DAT_0e069760;
    iVar1 = DAT_0e069758;
  }
  else {
    puVar3 = DAT_0e069764;
    iVar1 = DAT_0e06975c;
  }
  uVar4 = 0;
  uVar2 = 0;
  uVar5 = uVar6 >> 4;
  puVar7 = puVar3;
  do {
    if ((uVar5 < *puVar7) || (puVar7[1] <= uVar5)) {
      if (uVar5 < *puVar3) {
        uVar2 = 0;
        break;
      }
      if (puVar3[10] <= uVar5) {
        uVar2 = 100;
        break;
      }
    }
    else {
      puVar8 = (ushort *)(iVar1 + uVar4 * 2);
      uVar9 = uVar4;
      do {
        if ((*puVar8 <= uVar5) && (uVar5 < puVar8[1])) {
          uVar2 = uVar9;
          break;
        }
        uVar9 = uVar9 + 1;
        puVar8 = puVar8 + 1;
      } while (uVar4 + 10 != uVar9);
    }
    uVar4 = uVar4 + 10;
    puVar7 = puVar7 + 1;
  } while (uVar4 != 0x6e);
  if ((param_4 != 0) && (0x62 < uVar2)) {
    uVar2 = 99;
  }
  *param_2 = (char)uVar2;
  *param_3 = uVar6;
  iVar1 = DAT_0e069768;
  uVar6 = *(uint *)(DAT_0e069768 + 0xfec);
  if ((uVar6 & 0xffff) >> 8 == 0xa5) {
    if (uVar2 == 0) {
      uVar6 = 0;
    }
    *param_2 = (char)uVar6;
    *(undefined4 *)(iVar1 + 0xfec) = 0;
  }
  iVar1 = DAT_0e06976c;
  *(undefined2 *)(DAT_0e06976c + 4) = 0;
  *(undefined2 *)(iVar1 + 6) = 0;
  return;
}

