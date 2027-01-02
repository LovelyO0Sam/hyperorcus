
undefined1 FUN_0e07f078(undefined4 param_1,uint3 param_2)

{
  undefined4 *puVar1;
  undefined4 *puVar2;
  char cVar3;
  undefined4 uStack_c;
  
  puVar1 = DAT_0e07f184;
  uStack_c = (uint)param_2;
  FUN_0e07eb1c(*DAT_0e07f184);
  thunk_FUN_0e085394(0x5dc);
  FUN_0e07ef94(*puVar1);
  thunk_FUN_0e085394(0x5dc);
  puVar2 = DAT_0e07f188;
  FUN_0e07eb1c(*puVar1);
  FUN_0e07eb1c(*puVar2);
  thunk_FUN_0e085394(500);
  FUN_0e07ef94(*puVar2);
  thunk_FUN_0e085394(500);
  FUN_0e07eb1c(*puVar2);
  FUN_0e06dabc(0x3a,0x5a);
  FUN_0e07e2c0(0xbc,0);
  cVar3 = '.';
  FUN_0e087d96();
  do {
    thunk_FUN_0e085394(1000);
    cVar3 = cVar3 + -1;
    FUN_0e06db2c(0x6c,(int)&uStack_c + 3);
    if (cVar3 == '\0') {
      FUN_0e06dabc(0x7f,0x14);
      FUN_0e06dabc(0x6c,0);
      FUN_0e06dabc(0x7f,0);
      return 0;
    }
  } while (uStack_c._3_1_ != -0x80);
  FUN_0e06dabc(0x22,0);
  FUN_0e06dabc(0x55,0);
  FUN_0e06dabc(0x40,0);
  FUN_0e06dabc(0x68,1);
  FUN_0e06db2c(2,(int)&uStack_c + 3);
  FUN_0e06db2c(3,(int)&uStack_c + 3);
  FUN_0e06db2c(4,(int)&uStack_c + 3);
  FUN_0e06db2c(5,(int)&uStack_c + 3);
  FUN_0e06db2c(6,(int)&uStack_c + 3);
  FUN_0e06dabc(0x5b,0x40);
  FUN_0e06db2c(0x15,DAT_0e07f18c);
  return 1;
}

