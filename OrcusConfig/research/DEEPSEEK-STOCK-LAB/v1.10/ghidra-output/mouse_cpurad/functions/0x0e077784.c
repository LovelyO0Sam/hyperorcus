
undefined4 FUN_0e077784(int param_1,int param_2,int param_3)

{
  ushort uVar1;
  int iVar2;
  undefined1 uVar3;
  uint uVar4;
  code *pcVar5;
  uint uVar6;
  
  iVar2 = *(int *)(param_1 + 0x10);
  switch(*(undefined1 *)(param_2 + 1)) {
  case 1:
    uVar1 = *(ushort *)(param_2 + 2) >> 8;
    if (((uVar1 == 2) || (uVar1 == 3)) || (uVar1 == 1)) {
      uVar4 = (**(code **)(*(int *)(*(int *)(iVar2 + 0x10) + 4) + 4))
                        (iVar2,uVar1,(char)*(ushort *)(param_2 + 2),*(undefined2 *)(param_2 + 6),
                         *(undefined4 *)(param_3 + 0xc));
      if (0 < (int)uVar4) {
        param_3 = param_3 + 0xc;
        uVar6 = FUN_0e0814fa(param_3);
        if (uVar6 < uVar4) {
          uVar4 = FUN_0e0814fa(param_3,uVar4);
        }
        FUN_0e081484(param_3,uVar4);
        return 0;
      }
      if (uVar4 != 0) goto LAB_0e0777f4;
    }
    uVar4 = 0xffffff7a;
LAB_0e0777f4:
    iVar2 = FUN_0e0887ac();
    *(uint *)(DAT_0e077888 + iVar2) = uVar4;
    return 0;
  case 2:
    if (*(short *)(param_2 + 6) == 1) {
      if ((char)*(undefined2 *)(param_2 + 2) == '\0') {
        uVar3 = *(undefined1 *)(*(int *)(iVar2 + 0x10) + 0x34);
      }
      else {
        pcVar5 = *(code **)(*(int *)(*(int *)(iVar2 + 0x10) + 4) + 0x10);
        if (pcVar5 == (code *)0x0) break;
        uVar4 = (*pcVar5)();
        uVar3 = (undefined1)(uVar4 >> 2);
      }
LAB_0e0777ce:
      FUN_0e0814a2(param_3 + 0xc,uVar3);
      return 0;
    }
    break;
  case 3:
    if (((*(short *)(param_2 + 2) == 0) && (*(short *)(param_2 + 6) == 1)) &&
       (*(char *)(**(int **)(iVar2 + 4) + 6) != '\0')) {
      uVar3 = *(undefined1 *)(*(int *)(iVar2 + 0x10) + 0x35);
      goto LAB_0e0777ce;
    }
    break;
  case 6:
    uVar1 = *(ushort *)(param_2 + 2) >> 8;
    if (uVar1 == 0x21) {
      uVar4 = (uint)*(byte *)(**(int **)(iVar2 + 4) + 9);
      uVar6 = (uint)*(ushort *)(param_2 + 6);
      iVar2 = **(int **)(iVar2 + 4) + 9;
      if (uVar6 <= uVar4) {
        uVar4 = uVar6;
      }
    }
    else {
      if (uVar1 != 0x22) break;
      uVar6 = *(uint *)(*(int *)(iVar2 + 0x10) + 0xc);
      iVar2 = *(int *)(*(int *)(iVar2 + 0x10) + 8);
      uVar4 = (uint)*(ushort *)(param_2 + 6);
      if (uVar6 <= *(ushort *)(param_2 + 6)) {
        uVar4 = uVar6;
      }
    }
    FUN_0e081490(param_3 + 0xc,iVar2,uVar4,uVar6,param_1,param_2);
    return 0;
  }
  iVar2 = FUN_0e0887ac();
  *(undefined4 *)(DAT_0e077888 + iVar2) = 0xffffff7a;
  return 0;
}

