
undefined4 FUN_23004260(char *param_1,int param_2)

{
  char *pcVar1;
  char *pcVar2;
  char *pcVar3;
  byte *pbVar4;
  byte *pbVar5;
  char cVar6;
  undefined4 uVar7;
  int iVar8;
  int iVar9;
  byte bVar10;
  byte local_2d;
  undefined4 local_2c;
  undefined4 local_28;
  byte local_24;
  undefined1 uStack_21;
  char cStack_20;
  undefined1 local_1d;
  char cStack_1c;
  
  pcVar2 = FUN_2300441c;
  pcVar1 = _FUN_2300441c;
  if (param_1 == (char *)0x0) {
LAB_2300426c:
    uVar7 = 0;
  }
  else {
    if (*_FUN_2300441c == '\0') {
LAB_230042a8:
      if ((*pcRam2300442c == '\0') || (*pcRam23004424 != '\0')) {
        iVar8 = FUN_23004cc8(0,&local_2d,1);
        if (iVar8 != 0) {
          if (*pbRam23004430 != (local_2d & 0x1f)) {
            *pbRam23004430 = local_2d & 0x1f;
          }
        }
        iVar9 = FUN_23004cc8(1,&local_2d);
        pbVar4 = pbRam23004434;
        if (iVar9 == 0) {
          *pbRam23004434 = 0;
        }
        else {
          *pbRam23004434 = local_2d;
          iVar8 = iVar9;
        }
        local_28 = 0;
        iVar9 = FUN_23004cc8(2,&local_2c);
        pbVar5 = pbRam23004438;
        if (iVar9 == 0) {
          cVar6 = '\0';
          local_2c = 0;
          if (iVar8 == 0) {
            if (*pbRam23004438 == 0) goto LAB_2300426c;
            cVar6 = '\0';
          }
        }
        else if (param_2 == 1) {
          cVar6 = FUN_23004cc8(2,&local_28,4);
          cVar6 = cVar6 + '\x01';
        }
        else {
          cVar6 = '\x01';
        }
        local_24 = (*pbRam23004430 | *pbVar5) & 0x1f;
        if (*pbVar5 != 0) {
          *puRam2300443c = 1;
          *pbVar5 = 0;
        }
        if (*pbVar4 == 0) {
          bVar10 = 0;
        }
        else {
          local_24 = local_24 | (byte)(((~(uint)*pbVar4 & 0xff) >> 7) << 5);
          bVar10 = *pbVar4;
          if ((*pbVar4 & 0x80) != 0) {
            bVar10 = -bVar10;
          }
          bVar10 = bVar10 & 3;
        }
        local_24 = local_24 | bVar10 << 6;
        uStack_21 = (undefined1)((uint)local_2c >> 0x10);
        cStack_20 = (char)((uint)local_2c >> 0x18);
        local_1d = (undefined1)((uint)local_28 >> 0x10);
        cStack_1c = (char)((uint)local_28 >> 0x18);
        *param_1 = '\x02';
        param_1[2] = '\x02';
        if (cVar6 == '\x02') {
          *(uint *)(param_1 + 3) = CONCAT13(uStack_21,CONCAT21((undefined2)local_2c,local_24));
          param_1[0xb] = cStack_1c;
          *(uint *)(param_1 + 7) = CONCAT13(local_1d,CONCAT21((undefined2)local_28,cStack_20));
          *param_1 = '\v';
        }
        else {
          *(uint *)(param_1 + 3) = CONCAT13(uStack_21,CONCAT21((undefined2)local_2c,local_24));
          param_1[7] = cStack_20;
          *param_1 = '\a';
          if ((param_2 == 1) && (cVar6 == '\0')) {
            *puRam2300443c = 1;
          }
        }
        *FUN_2300441c = '\x02';
        *puRam23004428 = 1;
      }
      else {
        *param_1 = '\x02';
        param_1[2] = -0x57;
      }
    }
    else {
      if (*FUN_2300441c != '\0') goto LAB_230042a8;
      FUN_23004d1c(*_FUN_2300441c,param_1 + 2,param_1);
      pcVar3 = pcRam23004424;
      *param_1 = *param_1 + '\x01';
      cVar6 = *pcVar1;
      *pcVar1 = '\0';
      *pcVar3 = cVar6;
      *pcVar2 = cVar6;
      *puRam23004428 = 1;
    }
    uVar7 = 1;
  }
  return uVar7;
}

