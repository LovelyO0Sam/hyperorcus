
uint FUN_0e0686bc(int param_1,undefined4 param_2,undefined4 param_3)

{
  longlong lVar1;
  uint uVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  uint uVar6;
  uint uVar7;
  int iVar8;
  int iVar9;
  uint uVar10;
  int iVar11;
  
  uVar2 = 0;
  if (param_1 != 0) {
    if (*(char *)(param_1 + 2) == '\x01') {
      iVar9 = 0;
      *(undefined1 *)(param_1 + 6) = 5;
      uVar6 = (uint)*(ushort *)(param_1 + 4);
      iVar8 = param_1;
      uVar2 = 0;
      uVar10 = 10;
      iVar11 = param_1;
      do {
        lVar1 = (ulonglong)((uint)(iVar9 * 25000) >> 2) * (ulonglong)uVar6;
        iVar3 = FUN_0e0682a8((int)lVar1,(int)((ulonglong)lVar1 >> 0x20),DAT_0e068758,0,iVar11,uVar6,
                             param_3);
        uVar4 = iVar3 + 100;
        if (799 < uVar4) {
          uVar4 = 800;
        }
        uVar7 = (uint)(iVar9 * 25000) / 400 & 0xffff;
        uVar5 = uVar4 & 0xffff;
        if (iVar9 == 0) {
          iVar9 = 1;
          *(undefined2 *)(iVar8 + 8) = 0;
          *(short *)(iVar8 + 10) = (short)uVar4;
        }
        else {
          if (uVar7 <= uVar2) {
            uVar7 = uVar2 + 1 & 0xffff;
          }
          if (uVar5 < uVar10) {
            uVar5 = uVar10;
          }
          iVar9 = iVar9 + 1;
          *(short *)(iVar8 + 8) = (short)uVar7;
          *(short *)(iVar8 + 10) = (short)uVar5;
          if (iVar9 == 5) {
            uVar2 = FUN_0e07ffd4(param_1);
            return uVar2;
          }
        }
        iVar8 = iVar8 + 4;
        uVar2 = uVar7;
        uVar10 = uVar5;
      } while( true );
    }
    uVar2 = (uint)(*(char *)(param_1 + 2) == '\0');
  }
  return uVar2;
}

